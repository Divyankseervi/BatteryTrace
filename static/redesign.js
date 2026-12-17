/*
 * BatteryTrace product refresh.
 * Loaded after app.js so it can replace page renderers while retaining the
 * existing HTTP API, transaction logic, schema, security guard and SQL lab.
 * All variable values are escaped before HTML insertion. Mutations go through
 * the same /api endpoints as the original application.
 */
(() => {
  'use strict';

  const state = { assetOffset: 0, eventOffset: 0, lastRecall: null, issues: [] };
  const el = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => [...root.querySelectorAll(selector)];
  const safe = value => esc(value == null ? '' : String(value));
  const fmtNum = value => value == null ? '—' : Number(value).toLocaleString('en-IN');
  const dateOnly = value => safe(value ? String(value).slice(0, 10) : '—');
  const today = () => {
    const d = new Date();
    const local = new Date(d.getTime() - d.getTimezoneOffset() * 60000);
    return local.toISOString().slice(0, 10);
  };
  const currentUser = () => (S.users || []).find(user => user.user_id === S.user) || null;
  const currentRole = () => currentUser()?.role || 'SERVICE';
  const roleName = role => ({ MANUFACTURER: 'Manufacturer', SERVICE: 'Service', RECYCLER: 'Recycler', AUDITOR: 'Auditor' }[role] || role || 'Workspace');
  const typeName = type => ({ CELL: 'Cell', MODULE: 'Module', BATTERY_PACK: 'Battery pack', VEHICLE: 'Vehicle', STORAGE_SYSTEM: 'Storage system' }[type] || type || '—');
  const statusName = status => ({ ACTIVE: 'Active', IN_REPAIR: 'In repair', SECOND_LIFE: 'Second life', RECYCLED: 'Recycled', RETIRED: 'Retired' }[status] || status || 'Unknown');
  const statusClass = status => ({ ACTIVE: 'ok', SECOND_LIFE: 'info', IN_REPAIR: 'warn', RECYCLED: 'bad', RETIRED: 'neutral' }[status] || 'neutral');
  const chip = (label, cls = 'neutral') => `<span class="bt-chip ${cls}">${safe(label)}</span>`;
  const statusChip = status => chip(statusName(status), statusClass(status));
  const assetHref = code => `#/lineage/${encodeURIComponent(code)}`;
  const assetLink = code => `<a class="bt-asset-link mono" href="${assetHref(code)}">${safe(code)}</a>`;
  const pageHead = (title, subtitle, actions = '') => `<div class="bt-page-head"><div><h1>${safe(title)}</h1><p>${safe(subtitle)}</p></div><div class="bt-head-actions">${actions}</div></div>`;
  const panelHead = (title, subtitle = '', trailing = '') => `<div class="bt-panel-head"><div><h2>${safe(title)}</h2>${subtitle ? `<p>${safe(subtitle)}</p>` : ''}</div>${trailing}</div>`;
  const panel = (title, subtitle, body, trailing = '') => `<section class="bt-card bt-panel">${panelHead(title, subtitle, trailing)}<div class="bt-panel-body">${body}</div></section>`;
  const loading = message => `<div class="bt-loading" role="status">${safe(message || 'Loading records…')}</div>`;
  const errorBox = error => `<div class="bt-error" role="alert">${safe(error?.message || 'The request could not be completed.')}</div>`;
  const empty = message => `<div class="bt-empty">${safe(message || 'There are no matching records.')}</div>`;
  const cardKpi = (label, value, note, icon) => `<article class="bt-card bt-kpi"><div class="bt-kpi-top"><span class="bt-kpi-label">${safe(label)}</span><span class="bt-kpi-icon" aria-hidden="true">${safe(icon)}</span></div><div class="bt-kpi-value">${safe(value)}</div><div class="bt-kpi-note">${safe(note)}</div></article>`;
  const simpleTable = (headers, rows, emptyText = 'No records found.') => rows.length ? `<div class="bt-table-wrap"><table class="bt-table"><thead><tr>${headers.map(h => `<th scope="col">${safe(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(row => `<tr>${row.map(cell => `<td>${cell == null ? '—' : cell}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : empty(emptyText);
  const userFootnote = () => `<p class="bt-note bt-mt-10">Workspace roles are demonstration identities, not authenticated accounts. All starter records are synthetic.</p>`;

  function openDialog(title, body, submitLabel = 'Save', onSubmit = null) {
    const dlg = el('#dlg');
    if (!dlg) return;
    dlg.className = 'bt-dialog';
    dlg.innerHTML = `<form id="bt-action-form"><div class="bt-dialog-head"><h2 id="bt-dialog-title">${safe(title)}</h2><button class="bt-close" type="button" data-bt-action="close-dialog" aria-label="Close dialog">×</button></div><div class="bt-dialog-body">${body}<div class="bt-dialog-error" id="bt-dialog-error" role="alert"></div></div><div class="bt-dialog-foot"><button type="button" class="bt-btn" data-bt-action="close-dialog">Cancel</button><button type="submit" class="bt-btn primary" id="bt-dialog-submit">${safe(submitLabel)}</button></div></form>`;
    dlg.showModal();
    const form = el('#bt-action-form', dlg);
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const submit = el('#bt-dialog-submit', dlg);
      const error = el('#bt-dialog-error', dlg);
      submit.disabled = true;
      error.textContent = '';
      try {
        await onSubmit?.(form);
        dlg.close();
        route();
      } catch (err) {
        error.textContent = err.message || 'Could not save this change.';
        submit.disabled = false;
      }
    });
  }

  function field(label, name, options = {}) {
    const id = `bt-${name}`;
    const required = options.required === false ? '' : 'required';
    const full = options.full ? ' full' : '';
    let control;
    if (options.options) {
      control = `<select id="${id}" name="${safe(name)}" ${required}>${options.options.map(item => `<option value="${safe(item.value)}" ${item.selected ? 'selected' : ''}>${safe(item.label)}</option>`).join('')}</select>`;
    } else if (options.multiline) {
      control = `<textarea id="${id}" name="${safe(name)}" rows="3" maxlength="1000" ${options.required === false ? '' : 'required'} placeholder="${safe(options.placeholder || '')}"></textarea>`;
    } else {
      control = `<input id="${id}" name="${safe(name)}" type="${safe(options.type || 'text')}" value="${safe(options.value || '')}" ${options.min != null ? `min="${safe(options.min)}"` : ''} ${options.max != null ? `max="${safe(options.max)}"` : ''} ${options.step != null ? `step="${safe(options.step)}"` : ''} maxlength="${options.maxlength || 200}" ${options.required === false ? '' : 'required'} placeholder="${safe(options.placeholder || '')}">`;
    }
    return `<div class="bt-field${full}"><label for="${id}">${safe(label)}</label>${control}</div>`;
  }

  function eventDialog(assetCode = '') {
    const user = currentUser();
    const allowed = S.meta?.role_events?.[user?.role] || [];
    if (!allowed.length) {
      flash('The selected demonstration role cannot create lifecycle events.', 'warn');
      return;
    }
    const eventOptions = allowed.map(type => ({ value: type, label: type.replaceAll('_', ' ').toLowerCase().replace(/^./, c => c.toUpperCase()) }));
    const body = [
      field('Asset code', 'asset_code', { value: assetCode, placeholder: 'PACK-1001' }),
      field('Event type', 'event_type', { options: eventOptions }),
      field('Event date', 'event_at', { type: 'date', value: today() }),
      field('Location', 'location', { placeholder: 'Facility or city' }),
      field('Organisation', 'organization', { required: false, placeholder: user?.organization || 'Uses workspace organisation' }),
      field('Notes', 'notes', { required: false, multiline: true, full: true, placeholder: 'Describe what was observed or completed.' }),
      `<div class="bt-field full"><label>Evidence status</label><select name="evidence_status"><option value="SELF_REPORTED">Self reported</option><option value="UNKNOWN">Unknown</option></select><small class="bt-note">The prototype cannot independently attest evidence as verified.</small></div>`
    ].join('');
    openDialog('Record lifecycle event', body, 'Add event', async form => {
      const data = Object.fromEntries(new FormData(form).entries());
      data.idempotency_key = crypto.randomUUID ? crypto.randomUUID() : `bt-${Date.now()}-${Math.random().toString(16).slice(2)}`;
      await api('/api/events', { body: data });
      flash('Lifecycle event recorded. The passport, status and ledger were updated where required.', 'ok');
    });
  }

  function diagnosticDialog(assetCode = '') {
    if (!['MANUFACTURER', 'SERVICE'].includes(currentRole())) {
      flash('Diagnostic tests are available only to Manufacturer and Service demonstration roles.', 'warn');
      return;
    }
    const body = [
      field('Asset code', 'asset_code', { value: assetCode, placeholder: 'PACK-1001' }),
      field('Test date and time', 'test_time', { type: 'datetime-local', value: `${today()}T10:00` }),
      field('State of health (%)', 'state_of_health_pct', { type: 'number', min: 0, max: 100, step: '.1', placeholder: '96.5' }),
      field('Cycle count', 'cycle_count', { type: 'number', min: 0, required: false, placeholder: '142' }),
      field('Internal resistance (mΩ)', 'internal_resistance_mohm', { type: 'number', min: 0, step: '.01', required: false }),
      field('Cell temperature (°C)', 'cell_temp_celsius', { type: 'number', min: -40, max: 120, step: '.1', required: false }),
      field('Location', 'location', { required: false, placeholder: 'Service facility' }),
      field('Notes', 'notes', { required: false, multiline: true, full: true })
    ].join('');
    openDialog('Record battery health test', body, 'Save measurement', async form => {
      const data = Object.fromEntries(new FormData(form).entries());
      data.test_time = String(data.test_time || '').replace('T', ' ');
      data.idempotency_key = crypto.randomUUID ? crypto.randomUUID() : `bt-${Date.now()}`;
      await api('/api/diagnostics', { body: data });
      flash('Diagnostic measurement and linked TESTED event recorded.', 'ok');
    });
  }

  async function collectAssets(type = '') {
    const items=[]; let total=0;
    for(let offset=0;offset<5000;offset+=200){
      const query=new URLSearchParams({limit:'200',offset:String(offset),sort:'code'});
      if(type)query.set('type',type);
      const response=await api('/api/assets?'+query);
      total=response.total;items.push(...response.items);
      if(items.length>=total || !response.items.length)break;
    }
    return {items,total};
  }

  async function transferDialog(childCode = '') {
    const user = currentUser();
    if (!S.meta?.role_can_relink?.[user?.role]) {
      flash('The selected role cannot change component relationships.', 'warn');
      return;
    }
    const inventory=await collectAssets();
    const records=inventory.items;
    const eligible=records.filter(a=>!['RECYCLED','RETIRED'].includes(a.status));
    const presetPairs=[['Tata Nexon installation','PACK-NEXON-02','VEH-NEXON-EV','Factory assembly'],['Mahindra XUV installation','PACK-XUV-01','VEH-XUV400','Factory assembly'],['Solar BESS repurposing','PACK-SOLAR-02','STORE-SOLAR-02','Second-life storage']].filter(([,c,p])=>eligible.some(a=>a.asset_code===c)&&eligible.some(a=>a.asset_code===p));
    const presets=`<div class="full"><p class="bt-note">Select a recorded component and compatible host. ${inventory.total>records.length?'Selection limited to the first 5,000 assets. ':''}Presets fill the form only; review before saving.</p><div class="bt-head-actions">${presetPairs.map(([label,c,p,reason])=>`<button type="button" class="bt-btn small" data-preset-child="${safe(c)}" data-preset-parent="${safe(p)}" data-preset-reason="${safe(reason)}">${safe(label)}</button>`).join('')}</div></div>`;
    const body = [presets,
      field('Component / child asset', 'child_code', { options:[{value:'',label:'Choose component'},...eligible.filter(a=>['CELL','MODULE','BATTERY_PACK'].includes(a.asset_type)).map(a=>({value:a.asset_code,label:a.asset_code+' · '+typeName(a.asset_type),selected:a.asset_code===childCode}))] }),
      field('New parent asset', 'new_parent_code', { options:[{value:'',label:'Choose compatible parent'}] }),
      field('Effective date', 'effective_date', { type: 'date', value: today(), max: today() }),
      field('Location', 'location', { required: false, placeholder: 'Facility or city' }),
      field('Reason for transfer', 'reason', { multiline: true, full: true }),
      `<div class="full bt-head-actions">${['Factory assembly','Routine fleet swap','Second-life storage'].map(reason=>`<button type="button" class="bt-btn small" data-transfer-reason="${safe(reason)}">${safe(reason)}</button>`).join('')}</div>`
    ].join('');
    openDialog('Transfer a component', body, 'Apply transfer', async form => {
      const data = Object.fromEntries(new FormData(form).entries());
      data.idempotency_key = crypto.randomUUID ? crypto.randomUUID() : `bt-${Date.now()}`;
      await api('/api/transfers', { body: data });
      flash('The previous link was closed and the new dated link was created in one transaction.', 'ok');
    });
    const form=el('#bt-action-form');
    const child=form.elements.child_code,parent=form.elements.new_parent_code;
    const refresh=()=>{const chosen=eligible.find(a=>a.asset_code===child.value);const valid={CELL:['MODULE'],MODULE:['BATTERY_PACK'],BATTERY_PACK:['VEHICLE','STORAGE_SYSTEM']}[chosen?.asset_type]||[];const before=parent.value;parent.innerHTML='<option value="">Choose compatible parent</option>'+eligible.filter(a=>a.asset_code!==child.value&&valid.includes(a.asset_type)).map(a=>`<option value="${safe(a.asset_code)}">${safe(a.asset_code)} · ${safe(typeName(a.asset_type))}</option>`).join('');if([...parent.options].some(o=>o.value===before))parent.value=before;};
    child.addEventListener('change',refresh);refresh();
    all('[data-preset-child]',form).forEach(b=>b.onclick=()=>{child.value=b.dataset.presetChild;refresh();parent.value=b.dataset.presetParent;form.elements.reason.value=b.dataset.presetReason;});
    all('[data-transfer-reason]',form).forEach(b=>b.onclick=()=>{form.elements.reason.value=b.dataset.transferReason;});
  }

  async function closeLinkDialog(issueIndex) {
    const issue = state.issues[issueIndex];
    if (!issue || !['DQ-002','DQ-006'].includes(issue.rule_id)) return;
    if (!S.meta?.role_can_relink?.[currentRole()]) {
      flash('The selected role cannot correct relationship links.', 'warn');
      return;
    }
    const ids = [...String(issue.evidence || '').matchAll(/link#(\d+)/g)].map(match => match[1]);
    if (!ids.length) {
      flash('No relationship IDs were supplied by the data-quality finding.', 'bad');
      return;
    }
    const lineage = await api('/api/lineage/' + encodeURIComponent(issue.asset_code));
    const links = lineage.relationships.filter(r => ids.includes(String(r.relationship_id)));
    const historical = issue.rule_id === 'DQ-006';
    const candidates = links.filter(r => !r.valid_to || historical);
    if (!candidates.length) { flash('No eligible link remains. Refresh findings.','warn'); return; }
    const body = `<div class="bt-warning-box full">${safe(issue.detail)}<br>Use the original transfer record to choose the correct end date. Closed intervals may only be shortened, never extended.</div>${field('Relationship to correct', 'relationship_id', { options: candidates.map(r => ({value:r.relationship_id,label:'#'+r.relationship_id+' · '+r.p_code+' → '+r.c_code+' ('+r.valid_from+' to '+(r.valid_to||'open')+')'})) })}${field('Corrected end date','valid_to',{type:'date'})}<div class="full bt-note" id="bt-correction-boundary"></div>${field('Correction reason','reason',{full:true,multiline:true})}`;
    openDialog(historical?'Review historical overlap':'Correct a conflicting parent link', body, 'Save documented correction', async form => {
      const data = Object.fromEntries(new FormData(form).entries());
      data.correct_history = historical;
      await api('/api/relationships/close', { body:data });
      flash('Correction recorded in the ledger. Review remaining findings.','ok');
    });
    const form=el('#bt-action-form');
    const refresh=()=>{const r=candidates.find(x=>String(x.relationship_id)===form.elements.relationship_id.value);if(!r)return;const start=new Date(r.valid_from+'T00:00:00Z');start.setUTCDate(start.getUTCDate()+1);form.elements.valid_to.min=start.toISOString().slice(0,10);const end=r.valid_to?new Date(r.valid_to+'T00:00:00Z'):null;if(end)end.setUTCDate(end.getUTCDate()-1);form.elements.valid_to.max=end?end.toISOString().slice(0,10):today();form.elements.valid_to.value='';el('#bt-correction-boundary',form).textContent='Current interval: '+r.valid_from+' to '+(r.valid_to||'open')+'. Select a date supported by evidence.';};
    form.elements.relationship_id.addEventListener('change',refresh);refresh();
  }

  async function loadAssets(page, params = {}) {
    const query = new URLSearchParams({ limit: '25', offset: String(state.assetOffset) });
    for (const key of ['q', 'status', 'type', 'sort']) if (params[key]) query.set(key, params[key]);
    const data = await api(`/api/assets?${query}`);
    const rows = data.items.map(asset => [
      `${assetLink(asset.asset_code)}<div class="bt-subline">${safe(typeName(asset.asset_type))} · ${safe(asset.manufacturer)}</div>`,
      `${safe(asset.chemistry || '—')}<div class="bt-subline">${asset.capacity_kwh == null ? 'Capacity not recorded' : `${safe(asset.capacity_kwh)} kWh`}</div>`,
      safe(asset.batch_code || '—'),
      safe(asset.current_location || 'Not recorded'),
      asset.latest_soh == null ? chip('Not tested', 'neutral') : `${safe(Number(asset.latest_soh).toFixed(1))}%`,
      statusChip(asset.status),
      asset.passport_id ? `<button class="bt-btn small" data-bt-action="passport" data-code="${safe(asset.asset_code)}">${safe(asset.passport_id)}</button>` : chip('No active passport', 'warn'),
      asset.open_parents > 1 ? chip(`${asset.open_parents} parents`, 'bad') : safe(asset.open_parents),
      `<a class="bt-btn small" href="${assetHref(asset.asset_code)}">Inspect</a>`
    ]);
    const pager = data.total > data.limit ? `<div class="bt-pager"><button class="bt-btn small" data-bt-action="asset-page" data-dir="-1" ${data.offset === 0 ? 'disabled' : ''}>Previous</button><span>${data.offset + 1}–${Math.min(data.offset + data.items.length, data.total)} of ${data.total}</span><button class="bt-btn small" data-bt-action="asset-page" data-dir="1" ${data.offset + data.limit >= data.total ? 'disabled' : ''}>Next</button></div>` : '';
    const wrap = el('#bt-asset-results', page);
      if (wrap) el('#wf-register',page).innerHTML = Workflows.banner('Registry',data.total+(data.total===1?' asset':' assets'),'Open a row to inspect its passport.');
    if (wrap) wrap.innerHTML = simpleTable(['Asset', 'Chemistry / capacity', 'Batch', 'Last recorded location', 'Latest SoH', 'Lifecycle status', 'Passport', 'Open parents', ''], rows, 'No assets match the current filters.') + pager;
    const meta = el('#bt-asset-meta', page);
    if (meta) meta.textContent = `${fmtNum(data.total)} matching assets`;
  }

function roleDashboard(packs, summary, user, assets) {
  const role=user?.role||'SERVICE', active=packs.filter(a=>a.status==='ACTIVE'), stock=active.filter(a=>Number(a.open_parents)===0), fleet=active.filter(a=>Number(a.open_parents)===1), recovery=packs.filter(a=>['SECOND_LIFE','RECYCLED','RETIRED'].includes(a.status)), measured=fleet.filter(a=>a.latest_soh!=null&&Number.isFinite(Number(a.latest_soh)));
  const avg=measured.length?(measured.reduce((t,a)=>t+Number(a.latest_soh),0)/measured.length).toFixed(1)+'%':'No tests';
  const definitions={
    MANUFACTURER:['Assembly and inventory',stock,[['Unassigned active packs',stock.length],['Unambiguously linked active packs',fleet.length],['Active passports',summary.active_passports]],'transfer','Install / transfer'],
    SERVICE:['Fleet health and servicing',fleet,[['Linked active packs',fleet.length],['Measured packs',measured.length],['Mean measured SoH',avg]],'diagnostic','Log health test'],
    RECYCLER:['Second-life and material recovery',recovery,[['Second-life packs',packs.filter(a=>a.status==='SECOND_LIFE').length],['Recycled packs',packs.filter(a=>a.status==='RECYCLED').length],['Retired packs',packs.filter(a=>a.status==='RETIRED').length]],'event','Record lifecycle event'],
    AUDITOR:['Integrity and trace review',packs,[['Events checked',summary.audit?.checked??'Not checked'],['Open findings',summary.issues],['Chain status',summary.audit?.ok===true?'Passed':summary.audit?.ok===false?'Failed':'Unknown']],null,null]
  };
  const [title,rows,metrics,action,label]=definitions[role]||definitions.SERVICE;
  const allowed=action==='transfer'?S.meta?.role_can_relink?.[role]:action==='diagnostic'?['MANUFACTURER','SERVICE'].includes(role):action==='event'?(S.meta?.role_events?.[role]||[]).length:false;
  const cards=`<div class="bt-kpis bt-kpis-three">${metrics.map(([name,value])=>cardKpi(name,typeof value==='number'?fmtNum(value):value,'From recorded data','•')).join('')}</div>`;
  const table=simpleTable(['Pack','Batch','Placement','Status','SoH','Action'],rows.map(a=>[assetLink(a.asset_code),safe(a.batch_code||'Not recorded'),Number(a.open_parents)>1?chip('Conflicting parents','bad'):safe(a.host_product||a.current_location||'Not recorded'),statusChip(a.status),a.latest_soh==null?'Not tested':safe(a.latest_soh)+'%',allowed?`<button class="bt-btn small" data-bt-action="${safe(action)}" data-code="${safe(a.asset_code)}">${safe(label)}</button>`:`<a class="bt-btn small" href="${assetHref(a.asset_code)}">Inspect</a>`]),'No matching packs.');
  return panel(title,`${roleName(role)} view · ${packs.length} pack records loaded${assets.total>assets.items.length?' (partial result)':''}. Recorded health is not live telemetry.`,cards+table,role==='AUDITOR'?'<a class="bt-btn small" href="#/quality">Review findings</a>':'');
}

function assemblyPanel(d) {
  const rels=(d.relationships||[]).filter(r=>!r.valid_to);if(!rels.length)return panel('Assembly hierarchy (BOM)','Current recorded relationships.',empty('No open links.'));
  const nodes=new Map((d.nodes||[]).map(n=>[n.asset_code,n])),children=new Map(),childCodes=new Set(),allCodes=new Set();
  for(const r of rels){if(!children.has(r.p_code))children.set(r.p_code,[]);children.get(r.p_code).push(r.c_code);childCodes.add(r.c_code);allCodes.add(r.p_code);allCodes.add(r.c_code);}
  const roots=[...allCodes].filter(x=>!childCodes.has(x));let count=0;
  function branch(code,path){if(path.has(code))return `<li>${safe(code)} — repeated link</li>`;if(++count>500)return '<li>Display limit reached.</li>';const n=nodes.get(code),kids=children.get(code)||[],next=new Set(path);next.add(code);const label=`${assetLink(code)} ${chip(typeName(n?.asset_type))}${code===d.asset.asset_code?' '+chip('Selected','ok'):''}`;return kids.length?`<li><details open><summary>${label}</summary><ul>${kids.map(k=>branch(k,next)).join('')}</ul></details></li>`:`<li>${label}</li>`;}
  return panel('Assembly hierarchy (BOM)','Expand branches or select a component. Conflicting placements remain visible.',`<ul class="plain">${(roots.length?roots:[d.asset.asset_code]).map(x=>branch(x,new Set())).join('')}</ul>`);
}

function passportDialog(d) {
  const a=d.asset,p=d.passport||d.passport_history?.[0];if(!p){flash('No passport record is available.','warn');return;}
  const facts=[['Asset',a.asset_code],['Manufacturer',a.manufacturer],['Chemistry',a.chemistry],['Capacity (kWh)',a.capacity_kwh],['Passport ID',p.passport_id],['Version',p.passport_version],['Status',p.status],['Issued',p.issued_at],['Previous passport',p.previous_passport_id],['Latest measured SoH (%)',d.tests?.[0]?.state_of_health_pct],['Cycles',d.tests?.[0]?.cycle_count]];
  const body=`<div class="full"><p>BatteryTrace digital passport · synthetic demonstration record, not a regulatory certificate.</p>${simpleTable(['Field','Recorded value'],facts.map(([k,v])=>[safe(k),safe(v??'Not recorded')]))}<p class="bt-note">Export includes version history, declarations and diagnostic evidence.</p></div>`;
  openDialog('Digital battery passport',body,'Download JSON',async()=>{const payload={notice:'Synthetic demonstration passport; not independently certified',asset:a,passport:p,passport_history:d.passport_history,carbon:d.carbon,minerals:d.minerals,tests:d.tests,relationships:d.relationships};const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));const link=document.createElement('a');link.href=url;link.download=a.asset_code.replace(/[^a-zA-Z0-9_-]/g,'_')+'-passport.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
}

  PAGES.overview = async page => {
    page.innerHTML = loading('Reading the BatteryTrace dataset…');
    try {
      const [summary, events, assets] = await Promise.all([
        api('/api/summary'), api('/api/events?limit=7'), collectAssets('BATTERY_PACK')
      ]);
      const packs = assets.items.filter(a => a.asset_type === 'BATTERY_PACK');
      const audit = summary.audit || {};
      const c = summary.circularity || {};




      const attention = summary.attention || [];
      const attentionBody = attention.length ? `<div class="bt-attention-list">${attention.map(item => `<div class="bt-attention"><strong>${safe(item.rule_id)} · ${safe(item.title)}</strong><p>${safe(item.asset_code)} — ${safe(item.detail)}</p></div>`).join('')}</div><a class="bt-inline-link" href="#/quality">Review all data-quality findings →</a>` : `<div class="bt-success-box">No high-severity rules currently match the dataset.</div>`;
      const eventRows = events.items.map(event => [
        dateOnly(event.event_at), assetLink(event.asset_code), safe(event.event_type.replaceAll('_', ' ')),
        safe(event.organization), chip(event.evidence_status.replaceAll('_', ' ').toLowerCase(), event.evidence_status === 'VERIFIED' ? 'ok' : 'neutral')
      ]);
      const user = currentUser();
      const roleActions = [];
      if ((S.meta?.role_events?.[user?.role] || []).length) roleActions.push(`<button class="bt-action-card" data-bt-action="event"><span class="bt-action-icon">＋</span><span><b>Record lifecycle event</b><small>Append a dated event</small></span></button>`);
      if (['MANUFACTURER', 'SERVICE'].includes(user?.role)) roleActions.push(`<button class="bt-action-card" data-bt-action="diagnostic"><span class="bt-action-icon">⌁</span><span><b>Log a health test</b><small>Record SoH and cycle count</small></span></button>`);
      if (S.meta?.role_can_relink?.[user?.role]) roleActions.push(`<button class="bt-action-card" data-bt-action="transfer"><span class="bt-action-icon">⇄</span><span><b>Transfer a component</b><small>Update dated lineage</small></span></button>`);
      roleActions.push(`<a class="bt-action-card" href="#/recall"><span class="bt-action-icon">◎</span><span><b>Trace a component batch</b><small>Find connected packs and vehicles</small></span></a>`);
      roleActions.push(`<button class="bt-action-card" data-bt-action="verify"><span class="bt-action-icon">✓</span><span><b>Verify event chain</b><small>Recompute stored SHA-256 links</small></span></button>`);

      page.innerHTML = `

        ${pageHead('Overview', 'Track inventory, diagnostics, lifecycle records and exceptions in one workspace.', '<a class="bt-btn primary" href="#/assets">Open register</a>')}
        ${Workflows.banner('Active records',summary.active_passports+' passports', summary.issues+' data quality findings to review',Workflows.pack([c.active_mobility,c.second_life_storage,c.in_repair,c.recycled]))}
        <section class="bt-kpis" aria-label="Database summary">
          ${cardKpi('Tracked assets', fmtNum(summary.assets), 'All asset types and statuses', '▦')}
          ${cardKpi('Battery packs', fmtNum(summary.battery_packs), 'Battery pack records in Asset', '▰')}
          ${cardKpi('Active passports', fmtNum(summary.active_passports), 'Passport rows with ACTIVE status', '▤')}
          ${cardKpi('Lifecycle events', fmtNum(summary.events), 'Append-only event records', '≋')}
        </section>
        <div class="bt-grid bt-grid-equal">
          ${panel('Lifecycle distribution','All recorded asset types and lifecycle statuses.',Workflows.distribution(summary.by_status))}
          ${panel('Items needing attention', 'High-severity data-quality rule matches from this database.', `${attentionBody}<div class="bt-spacer-10"></div>${audit.ok ? `<div class="bt-success-box">Event chain passed · ${fmtNum(audit.checked)} records checked.</div>` : `<div class="bt-warning-box">Event chain failed at event #${safe(audit.first_bad_event_id)}. ${safe(audit.reason)}</div>`}`)}
        </div>
        ${panel('Shortcuts', 'Actions available to the currently selected demonstration role.', `<div class="bt-actions-grid">${roleActions.join('')}</div>${userFootnote()}`)}
        <div class="bt-spacer-14"></div>
        ${roleDashboard(packs, summary, user, assets)}
        <div class="bt-spacer-14"></div>
        ${panel('Circular economy', 'Recorded pack lifecycle states and material declarations; not live telemetry.', `<div class="bt-facts">${[['Active packs',c.active_mobility],['Second-life packs',c.second_life_storage],['In repair',c.in_repair],['Recycled packs',c.recycled],['Mean latest recorded SoH (%)',c.avg_fleet_soh],['Mean carbon intensity (kg CO₂e/kWh)',c.avg_carbon_intensity],['Declared lithium (kg)',c.minerals_tracked?.lithium_kg],['Declared cobalt (kg)',c.minerals_tracked?.cobalt_kg],['Declared nickel (kg)',c.minerals_tracked?.nickel_kg]].map(([label,value])=>`<div class="bt-fact"><span>${safe(label)}</span><b>${safe(value??'Not recorded')}</b></div>`).join('')}</div>`)}
        <div class="bt-spacer-14"></div>
        ${panel('Recent lifecycle activity', 'Most recent recorded events returned by the API.', simpleTable(['Date', 'Asset', 'Event', 'Organisation', 'Evidence status'], eventRows, 'No lifecycle events are recorded yet.'), `<a class="bt-inline-link" href="#/ledger">Open event ledger →</a>`)}
        <div class="bt-spacer-14"></div>
        ${panel('Battery pack register snapshot', `${packs.length} battery pack records returned from the current dataset.`, simpleTable(['Battery pack', 'Batch', 'Chemistry', 'Capacity', 'Status', 'Latest SoH', ''], packs.slice(0, 8).map(asset => [assetLink(asset.asset_code), safe(asset.batch_code || '—'), safe(asset.chemistry || '—'), asset.capacity_kwh == null ? '—' : `${safe(asset.capacity_kwh)} kWh`, statusChip(asset.status), asset.latest_soh == null ? 'Not tested' : `${safe(Number(asset.latest_soh).toFixed(1))}%`, `<a class="bt-btn small" href="${assetHref(asset.asset_code)}">Inspect</a>`]), 'No battery packs in this database.'), `<a class="bt-inline-link" href="#/assets?type=BATTERY_PACK">All battery packs →</a>`)}
        <p class="bt-note bt-mt-12">Summary timestamp: ${safe(summary.as_of)} · Average SoH and carbon fields are shown only where the underlying API returns a value; no fallback values are invented.</p>`;
    } catch (error) { page.innerHTML = errorBox(error); }
  };

  PAGES.assets = async page => {
    page.innerHTML = `
      ${pageHead('Asset registry', 'Find batteries and components, inspect their current placement, and export matching records.', '<button class="bt-btn primary" type="submit" form="bt-asset-filters">Search</button>')}
      <div id="wf-register"></div>
      <form class="bt-toolbar" id="bt-asset-filters">
        <div class="bt-field bt-field-wide"><label for="bt-q">Search code, batch or manufacturer</label><input id="bt-q" name="q" type="search" placeholder="e.g. PACK-1001 or NC-2024-W03" autocomplete="off"></div>
        <div class="bt-field"><label for="bt-status">Lifecycle status</label><select id="bt-status" name="status"><option value="">All statuses</option>${['ACTIVE', 'IN_REPAIR', 'SECOND_LIFE', 'RECYCLED', 'RETIRED'].map(v => `<option value="${v}">${statusName(v)}</option>`).join('')}</select></div>
        <div class="bt-field"><label for="bt-type">Asset type</label><select id="bt-type" name="type"><option value="">All types</option>${['BATTERY_PACK', 'VEHICLE', 'STORAGE_SYSTEM', 'MODULE', 'CELL'].map(v => `<option value="${v}">${typeName(v)}</option>`).join('')}</select></div>
        <div class="bt-field"><label for="bt-sort">Sort</label><select id="bt-sort" name="sort"><option value="type">Type and code</option><option value="code">Code</option><option value="status">Status</option><option value="last_event">Latest event</option></select></div>
        <button class="bt-btn primary" type="submit">Apply filters</button>
        <a class="bt-btn" id="bt-csv" href="/api/assets.csv" download>Export CSV</a>
      </form>
      <section class="bt-card bt-panel">${panelHead('Asset records', 'Filter results are loaded from the local SQLite database.', '<span id="bt-asset-meta" class="bt-note"></span>')}<div id="bt-asset-results">${loading()}</div></section>`;
    const form = el('#bt-asset-filters', page);
    const preset = new URLSearchParams(location.hash.split('?')[1] || '');
    for (const name of ['q', 'status', 'type', 'sort']) if (preset.has(name)) el(`[name="${name}"]`, form).value = preset.get(name);
    const apply = async event => {
      event?.preventDefault();
      state.assetOffset = 0;
      const values = Object.fromEntries(new FormData(form).entries());
      const csv = new URLSearchParams();
      for (const [key, value] of Object.entries(values)) if (value) csv.set(key, value);
      el('#bt-csv', page).href = '/api/assets.csv?' + csv.toString();
      el('#bt-asset-results', page).innerHTML = loading('Filtering assets…');
      try { await loadAssets(page, values); } catch (error) { el('#bt-asset-results', page).innerHTML = errorBox(error); }
    };
    form.addEventListener('submit', apply);
    await apply();
  };

  PAGES.lineage = async (page, code) => {
    page.innerHTML = loading('Loading the selected asset and its recorded lineage…');
    try {
      if (!code) {
        const result = await api('/api/assets?limit=200&sort=code');
        code = result.items.some(a => a.asset_code === 'PACK-1001') ? 'PACK-1001' : result.items[0]?.asset_code;
      }
      if (!code) { page.innerHTML = empty('The asset register is empty.'); return; }
      const [d, assets] = await Promise.all([
        api('/api/lineage/' + encodeURIComponent(code)), api('/api/assets?limit=200&sort=code')
      ]);
      S.currentLineage = d;
      const a = d.asset;
      const activeLinks = d.relationships.filter(r => !r.valid_to);
      const parentLinks = activeLinks.filter(r => r.c_code === a.asset_code);
      const childLinks = activeLinks.filter(r => r.p_code === a.asset_code);
      const latestTest = d.tests?.[0];
      const latestEvent = d.events?.[d.events.length - 1];
      const parentLine = parentLinks.length ? parentLinks.map(r => `${assetLink(r.p_code)} <small>${safe(r.relationship_type)}</small>`).join('<br>') : 'No open parent recorded';
      const childLine = childLinks.length ? childLinks.map(r => `${assetLink(r.c_code)} <small>${safe(r.relationship_type)}</small>`).join('<br>') : 'No open children recorded';
      const placement = [
        ...parentLinks.map(r=>['Parent',assetLink(r.p_code),safe(typeName(r.p_type))]),
        ['Selected',safe(a.asset_code),safe(typeName(a.asset_type))],
        ...childLinks.map(r=>['Component',assetLink(r.c_code),safe(typeName(r.c_type))])
      ];
      const relationshipTable = d.relationships.map(r => [
        `${assetLink(r.p_code)} → ${assetLink(r.c_code)}`,
        safe(r.relationship_type.replaceAll('_', ' ')), dateOnly(r.valid_from), dateOnly(r.valid_to),
        r.valid_to ? chip('Closed', 'neutral') : chip('Open', 'ok')
      ]);
      const eventRows = d.events.map(event => `<li><time>${dateOnly(event.event_at)}</time><div><b>${safe(event.event_type.replaceAll('_', ' '))}</b><p>${safe(event.organization)} · ${safe(event.location)}</p><p>${safe(event.notes || 'No notes recorded.')}</p><div class="bt-note">Event #${fmtNum(event.event_id)} · ${safe(event.actor_id || 'No actor')} · ${safe(event.evidence_status)}</div></div></li>`).join('');
      const testRows = (d.tests || []).map(test => [safe(test.test_time), safe(test.test_result_id), test.state_of_health_pct == null ? '—' : `${safe(test.state_of_health_pct)}%`, fmtNum(test.cycle_count), test.internal_resistance_mohm == null ? '—' : `${safe(test.internal_resistance_mohm)} mΩ`, test.cell_temp_celsius == null ? '—' : `${safe(test.cell_temp_celsius)} °C`]);
      const passportRows = (d.passport_history || []).map(passport => [safe(passport.passport_id), `v${fmtNum(passport.passport_version)}`, statusChip(passport.status), dateOnly(passport.issued_at), safe(passport.previous_passport_id || '—')]);
      const hasWarning = parentLinks.length > 1;
      const actionButtons = [];
      if ((S.meta?.role_events?.[currentRole()] || []).length) actionButtons.push(`<button class="bt-btn primary" data-bt-action="event" data-code="${safe(a.asset_code)}">Record event</button>`);
      if (['MANUFACTURER', 'SERVICE'].includes(currentRole()) && !['RECYCLED', 'RETIRED'].includes(a.status)) actionButtons.push(`<button class="bt-btn" data-bt-action="diagnostic" data-code="${safe(a.asset_code)}">Add health test</button>`);
      if (S.meta?.role_can_relink?.[currentRole()] && ['CELL', 'MODULE', 'BATTERY_PACK'].includes(a.asset_type) && !['RECYCLED', 'RETIRED'].includes(a.status)) actionButtons.push(`<button class="bt-btn" data-bt-action="transfer" data-code="${safe(a.asset_code)}">Transfer component</button>`);
      if(d.passport || d.passport_history?.length) actionButtons.push(`<button class="bt-btn" data-bt-action="passport" data-code="${safe(a.asset_code)}">View digital passport</button>`);
      actionButtons.push(`<a class="bt-btn" href="#/recall?codes=${encodeURIComponent(a.asset_code)}&direction=up">Trace upstream</a>`);
      if (['BATTERY_PACK', 'MODULE', 'VEHICLE', 'STORAGE_SYSTEM'].includes(a.asset_type)) actionButtons.push(`<a class="bt-btn" href="#/recall?codes=${encodeURIComponent(a.asset_code)}&direction=down">Trace contents</a>`);

      page.innerHTML = `
        ${pageHead('Passport & lineage', 'Inspect battery identity, component structure, placement history and recorded measurements.', `${actionButtons[0]?.includes('data-bt-action="event"')?actionButtons.shift():''}<form id="bt-go-asset" class="bt-head-actions"><select name="asset_code" aria-label="Choose asset">${assets.items.map(asset => `<option value="${safe(asset.asset_code)}" ${asset.asset_code === a.asset_code ? 'selected' : ''}>${safe(asset.asset_code)}</option>`).join('')}</select><button class="bt-btn" type="submit">Open</button></form>`)}
        ${Workflows.banner(a.asset_code,latestTest?.state_of_health_pct==null?typeName(a.asset_type):latestTest.state_of_health_pct+'% SoH', [latestTest?.cycle_count==null?'':latestTest.cycle_count+' cycles',d.passport?.passport_id?'Passport '+d.passport.passport_id:'',statusName(a.status)].filter(Boolean).join('   /   '),Workflows.steps([childLinks.length?childLinks.length+' child links':'No children',typeName(a.asset_type),parentLinks.length?parentLinks.length+(parentLinks.length===1?' parent':' parents'):'No parent']))}
        ${panel('Current placement','Open relationships only',simpleTable(['Level','Identifier','Type'],placement))}
        <section class="bt-asset-hero"><div><h2>${safe(a.asset_code)}</h2><p>${safe(typeName(a.asset_type))} · ${safe(a.manufacturer)} · Created ${dateOnly(a.created_at)}</p></div>${statusChip(a.status)}</section>
        ${hasWarning ? `<div class="bt-warning-box">This asset currently has ${parentLinks.length} open parent records. Its recorded physical placement is ambiguous. Inspect the Data Quality page before using the lineage for an operational decision.</div>` : ''}
        <section class="bt-card bt-panel"><div class="bt-facts">
          <div class="bt-fact"><span>Asset type</span><b>${safe(typeName(a.asset_type))}</b></div>
          <div class="bt-fact"><span>Chemistry</span><b>${safe(a.chemistry || 'Not recorded')}</b></div>
          <div class="bt-fact"><span>Rated capacity</span><b>${a.capacity_kwh == null ? 'Not recorded' : `${safe(a.capacity_kwh)} kWh`}</b></div>
          <div class="bt-fact"><span>Production batch</span><b>${safe(a.batch_code || 'Not recorded')}</b></div>
          <div class="bt-fact"><span>Latest SoH</span><b>${latestTest?.state_of_health_pct == null ? 'No test recorded' : `${safe(latestTest.state_of_health_pct)}%`}</b></div>
          <div class="bt-fact"><span>Latest cycle count</span><b>${latestTest?.cycle_count == null ? 'Not recorded' : fmtNum(latestTest.cycle_count)}</b></div>
          <div class="bt-fact"><span>Last recorded location</span><b>${safe(latestEvent?.location || 'Not recorded')}</b></div>
          <div class="bt-fact"><span>Active passport</span><b>${safe(d.passport?.passport_id || 'None')}</b></div>
        </div><div class="bt-panel-body"><div class="bt-head-actions">${actionButtons.join(' ')}</div></div></section>
        <div class="bt-spacer-14"></div>
        <div class="bt-grid bt-grid-equal">
          ${panel('Recorded upstream and downstream links', 'Only currently open relationships are represented in this compact view.', `<div class="bt-note">Open parents</div><div class="bt-small-gap">${parentLine}</div><div class="bt-note bt-mt-8">Open children</div><div class="bt-small-gap">${childLine}</div>`)}
          ${panel('Passport version history', 'An active passport can be superseded by a linked later version.', simpleTable(['Passport ID', 'Version', 'Status', 'Issued', 'Previous version'], passportRows, 'No passport history is recorded for this asset.'))}
        </div>
        <div class="bt-spacer-14"></div>
        ${assemblyPanel(d)}
        <div class="bt-spacer-14"></div>
        ${panel('Dated relationship history', 'Relationship validity uses [valid_from, valid_to); the end date is exclusive.', simpleTable(['Parent → child', 'Relationship', 'Valid from', 'Valid to', 'State'], relationshipTable, 'No parent-child relationships are recorded.'))}
        <div class="bt-spacer-14"></div>
        ${panel('Health test history', 'Measurements are user-entered demo records, not a live BMS feed.', simpleTable(['Test time', 'Test ID', 'SoH', 'Cycles', 'Resistance', 'Temperature'], testRows, 'No diagnostic tests are recorded for this asset.'))}
        <div class="bt-spacer-14"></div>
        ${panel('Lifecycle event history', `${d.events.length} events attached to this asset.`, eventRows ? `<ol class="bt-timeline">${eventRows}</ol>` : empty('No lifecycle events are recorded for this asset.'))}
        ${d.carbon ? `<div class="bt-spacer-14"></div>${panel('Carbon declaration', 'Stored declaration fields; the prototype does not independently validate the certifier.', `<div class="bt-facts"><div class="bt-fact"><span>Total intensity</span><b>${safe(d.carbon.total_kg_co2e_per_kwh)} kg CO₂e/kWh</b></div><div class="bt-fact"><span>Carbon class</span><b>${safe(d.carbon.carbon_class)}</b></div><div class="bt-fact"><span>Declared by</span><b>${safe(d.carbon.certified_by)}</b></div><div class="bt-fact"><span>Declared at</span><b>${dateOnly(d.carbon.declared_at)}</b></div>${[['Raw materials',d.carbon.raw_material_kg_co2e],['Manufacturing',d.carbon.manufacturing_kg_co2e],['Transport',d.carbon.transport_kg_co2e],['Recycling offset',d.carbon.recycling_offset_kg_co2e]].map(([k,v])=>`<div class="bt-fact"><span>${safe(k)}</span><b>${v==null?'Not recorded':safe(v)+' kg CO₂e'}</b></div>`).join('')}</div>`)}` : ''}
        ${d.minerals ? `<div class="bt-spacer-14"></div>${panel('Critical mineral record', 'Stored quantities and recycled-content declarations; not independently certified by this prototype.', `<div class="bt-facts"><div class="bt-fact"><span>Lithium</span><b>${safe(d.minerals.lithium_kg)} kg</b></div><div class="bt-fact"><span>Cobalt</span><b>${safe(d.minerals.cobalt_kg)} kg</b></div><div class="bt-fact"><span>Nickel</span><b>${safe(d.minerals.nickel_kg)} kg</b></div><div class="bt-fact"><span>EPR reference</span><b>${safe(d.minerals.epr_certificate_id || 'Not recorded')}</b></div>${[['Manganese (kg)',d.minerals.manganese_kg],['Recycled lithium (%)',d.minerals.recycled_lithium_pct],['Recycled cobalt (%)',d.minerals.recycled_cobalt_pct],['Recycled nickel (%)',d.minerals.recycled_nickel_pct]].map(([k,v])=>`<div class="bt-fact"><span>${safe(k)}</span><b>${safe(v??'Not recorded')}</b></div>`).join('')}</div>`)}` : ''}`;
      el('#bt-go-asset', page).addEventListener('submit', event => {
        event.preventDefault();
        const next = new FormData(event.currentTarget).get('asset_code');
        location.hash = assetHref(next);
      });
    } catch (error) { page.innerHTML = errorBox(error); }
  };

  PAGES.recall = async (page, _args, params = new URLSearchParams()) => {
    const prefBatch = params.get('batch') || '';
    const prefCodes = params.get('codes') || '';
    const prefDirection = params.get('direction') || 'up';
    page.innerHTML = `
      ${pageHead('Recall & trace', 'Trace the assets connected to a component or production batch. Results are limited to the relationships recorded in this database.', '<button class="bt-btn primary" type="submit" form="bt-recall-form">Run trace</button>')}
      <div id="wf-trace">${Workflows.trace()}</div>
      <details class="bt-card bt-panel wf-query" open><summary>Trace settings</summary>
      <form id="bt-recall-form" class="bt-panel-body">
        <div class="bt-grid bt-grid-equal">
          <div class="bt-field"><label for="bt-scope">Starting point</label><select name="scope" id="bt-scope"><option value="batch" ${prefBatch ? 'selected' : ''}>Production batch</option><option value="codes" ${!prefBatch ? 'selected' : ''}>Asset code(s)</option></select></div>
          <div class="bt-field"><label for="bt-scope-value">Batch or asset code</label><input name="scope_value" id="bt-scope-value" value="${safe(prefBatch || prefCodes)}" placeholder="NC-2024-W03 or CELL-1001-A1" required></div>
          <div class="bt-field"><label for="bt-direction">Trace direction</label><select name="direction" id="bt-direction"><option value="up" ${prefDirection === 'up' ? 'selected' : ''}>Upstream — where is it used?</option><option value="down" ${prefDirection === 'down' ? 'selected' : ''}>Downstream — what does it contain?</option></select></div>
          <div class="bt-field"><label for="bt-mode">Relationship time window</label><select name="mode" id="bt-mode"><option value="CURRENT">Currently open links</option><option value="AS_OF">Links valid on a date</option><option value="ALL">All historical links</option></select></div>
          <div class="bt-field" id="bt-asof-wrap" hidden><label for="bt-asof">Reference date</label><input name="as_of" id="bt-asof" type="date" value="${today()}"></div>
          <div class="bt-field"><label for="bt-depth">Maximum depth (1–12)</label><input name="max_depth" id="bt-depth" type="number" min="1" max="12" value="8" required></div>
        </div>
        <div class="bt-head-actions bt-mt-13"><button type="submit" class="bt-btn primary">Run trace</button><button type="reset" class="bt-btn">Clear form</button></div>
      </form></details>
      <div id="bt-recall-results" class="bt-mt-14"></div>`;
    const form = el('#bt-recall-form', page);
    const sync = () => {
      const isAsOf = el('#bt-mode', form).value === 'AS_OF';
      el('#bt-asof-wrap', form).hidden = !isAsOf;
      const isBatch = el('#bt-scope', form).value === 'batch';
      el('#bt-scope-value', form).placeholder = isBatch ? 'NC-2024-W03' : 'CELL-1001-A1, CELL-1001-A2';
    };
    form.addEventListener('change', sync); sync();
    let request = 0;
    const clearTrace = () => {
      request++;
      state.lastRecall = null;
      el('#wf-trace',page).innerHTML = Workflows.trace();
      el('#bt-recall-results',page).replaceChildren();
    };
    form.addEventListener('input', clearTrace);
    form.addEventListener('reset', () => {clearTrace(); setTimeout(sync,0);});
    form.addEventListener('submit', async event => {
      event.preventDefault();
      clearTrace(); const ticket = request;
      const values = Object.fromEntries(new FormData(form).entries());
      const query = new URLSearchParams({ direction: values.direction, mode: values.mode, max_depth: values.max_depth });
      query.set(values.scope === 'batch' ? 'batch' : 'codes', values.scope_value.trim());
      if (values.mode === 'AS_OF') query.set('as_of', values.as_of);
      const out = el('#bt-recall-results', page);
      out.innerHTML = loading('Tracing relationships…');
      try {
        const report = await api('/api/recall?' + query.toString());
        if (ticket !== request || !form.isConnected) return;
        el('#wf-trace', page).innerHTML = Workflows.trace(report);
        state.lastRecall = { report, query: query.toString() };
        renderRecall(out, report);
        form.closest('details').open=false;
        window.scrollTo({top:0,behavior:'instant'});
      } catch (error) { if(ticket===request) out.innerHTML = errorBox(error); }
    });
    if (prefBatch || prefCodes) form.requestSubmit();
  };

  function renderRecall(out, report) {
    const rows = report.affected.map(asset => [
      asset.depth === 0 ? chip('Start', 'info') : fmtNum(asset.depth), assetLink(asset.asset_code), safe(typeName(asset.asset_type)),
      statusChip(asset.status), `<span class="mono">${safe(asset.path.join(' → '))}</span>`,
      asset.via_closed_link ? chip('Past link', 'warn') : chip('Recorded', 'ok')
    ]);
    const warnings = report.warnings.length ? `<div class="bt-warning-box"><b>${report.warnings.length} uncertainty warning(s)</b><ul>${report.warnings.map(w => `<li>${safe(w.message)}</li>`).join('')}</ul></div>` : `<div class="bt-success-box">No recall-specific gaps were detected in the returned relationship set. This does not prove the source register is complete.</div>`;
    out.innerHTML = `
      <section class="bt-card bt-panel">${panelHead('Exposure path', `${report.counts.affected_total} distinct assets returned · ${report.scope.direction.toUpperCase()} · ${report.scope.mode}${report.scope.as_of ? ` · ${report.scope.as_of}` : ''}`, `<button class="bt-btn small" data-bt-action="recall-json">Export JSON</button><a class="bt-btn small" href="/api/recall.csv?${safe(state.lastRecall.query)}">Export CSV</a>`)}
        <div class="bt-panel-body">${warnings}
        ${simpleTable(['Depth', 'Asset', 'Type', 'Status', 'Shortest recorded path', 'Relationship'], rows, 'No connected assets were found.')}
        <p class="bt-note">${safe(report.method)}</p>
        <div class="bt-kpis bt-kpis-three">${cardKpi('Affected assets', fmtNum(report.counts.affected_total), 'Distinct assets in trace result', '◎')}${cardKpi('Starting records', fmtNum(report.counts.start_assets), 'Assets or cells in selected scope', '⌖')}${cardKpi('Maximum depth', fmtNum(report.scope.max_depth), report.truncated ? 'Depth limit reached' : 'Trace depth setting', '↕')}</div>
        <p class="bt-note bt-mt-12">${safe(report.disclaimer)}</p></div>
      </section>`;
  }

  PAGES.ledger = async page => {
    page.innerHTML = `
      ${pageHead('Ledger & audit', 'Chronological lifecycle records and a recomputed SHA-256 chain check. A valid hash chain is not evidence that the recorded facts were true.', `<button class="bt-btn" data-bt-action="verify">Verify chain</button><button class="bt-btn" data-bt-action="audit-json">Export audit JSON</button><button class="bt-btn primary" type="submit" form="bt-ledger-filters">Filter events</button>`)}
      <div id="wf-ledger"></div>
      <div id="bt-ledger-verification"></div>
      ${(S.meta?.role_events?.[currentRole()] || []).length ? '<button class="bt-btn" data-bt-action="event">Record event</button>' : ''}
      <form class="bt-toolbar" id="bt-ledger-filters"><div class="bt-field bt-field-wide"><label for="bt-event-q">Search notes, organisation, location or asset</label><input id="bt-event-q" name="q" type="search" placeholder="Search event records"></div><div class="bt-field"><label for="bt-event-type">Event type</label><select id="bt-event-type" name="type"><option value="">All types</option>${(S.meta?.event_types || []).map(type => `<option value="${safe(type)}">${safe(type.replaceAll('_', ' '))}</option>`).join('')}</select></div><button class="bt-btn primary" type="submit">Search ledger</button></form>
      <section class="bt-card bt-panel">${panelHead('Recent events', 'Event order is shown by event date, then event ID.', '<span id="bt-event-meta" class="bt-note"></span>')}<div id="bt-event-results">${loading()}</div></section>`;
    const form = el('#bt-ledger-filters', page);
    const apply = async event => {
      event?.preventDefault(); state.eventOffset = 0;
      await loadEvents(page, Object.fromEntries(new FormData(form).entries()));
    };
    form.addEventListener('submit', apply);
    const verify = await api('/api/audit/verify');
    showVerification(verify, el('#bt-ledger-verification', page));
    await apply();
  };

  async function loadEvents(page, params = {}) {
    const query = new URLSearchParams({ limit: '25', offset: String(state.eventOffset) });
    for (const key of ['q', 'type']) if (params[key]) query.set(key, params[key]);
    const out = el('#bt-event-results', page);
    out.innerHTML = loading('Loading ledger entries…');
    try {
      const data = await api('/api/events?' + query.toString());
      if (!out.isConnected) return;
      el('#wf-ledger',page).innerHTML = Workflows.banner('History',data.total+(data.total===1?' event':' events'),'Event order and hash order can differ.');
      const rows = data.items.map(event => [dateOnly(event.event_at), fmtNum(event.event_id), assetLink(event.asset_code), safe(event.event_type.replaceAll('_', ' ')), `${safe(event.organization)}<div class="bt-subline">${safe(event.location)}</div>`, safe(event.actor_id || '—'), chip(event.evidence_status.replaceAll('_', ' ').toLowerCase(), event.evidence_status === 'VERIFIED' ? 'ok' : 'neutral'), `<button class="bt-btn small" data-bt-action="event-detail" data-event-id="${safe(event.event_id)}">Details</button>`]);
      out.innerHTML = simpleTable(['Date', 'ID', 'Asset', 'Event', 'Organisation / location', 'Actor', 'Evidence', ''], rows, 'No matching events.') + (data.total > data.limit ? `<div class="bt-pager"><button class="bt-btn small" data-bt-action="event-page" data-dir="-1" ${data.offset === 0 ? 'disabled' : ''}>Previous</button><span>${data.offset + 1}–${data.offset + data.items.length} of ${data.total}</span><button class="bt-btn small" data-bt-action="event-page" data-dir="1" ${data.offset + data.limit >= data.total ? 'disabled' : ''}>Next</button></div>` : '');
      el('#bt-event-meta', page).textContent = `${fmtNum(data.total)} matching events`;
      state.eventRows = data.items;
    } catch (error) { out.innerHTML = errorBox(error); }
  }

  function showVerification(result, target) {
    if (!target) return;
    target.innerHTML = result.ok ? `<div class="bt-success-box"><b>Hash chain verified.</b> ${fmtNum(result.checked)} event records were recomputed in order. Tip hash: <span class="bt-hash">${safe(result.tip_hash || 'Empty chain')}</span></div>` : `<div class="bt-warning-box"><b>Hash-chain verification failed at event #${safe(result.first_bad_event_id)}.</b> ${safe(result.reason)}</div>`;
  }

  PAGES.quality = async page => {
    page.innerHTML = loading('Evaluating data-quality rules…');
    try {
      const [rules, issues] = await Promise.all([api('/api/rules'), api('/api/issues')]);
      state.issues = issues;
      const high = issues.filter(issue => issue.severity === 'HIGH').length;
      const medium = issues.filter(issue => issue.severity === 'MEDIUM').length;
      const ruleRows = rules.map(rule => [safe(rule.rule_id), `<span class="bt-severity ${safe(rule.severity)}">${safe(rule.severity)}</span>`, safe(rule.title), fmtNum(issues.filter(issue => issue.rule_id === rule.rule_id).length), safe(rule.limits)]);
      const issueRows = issues.map((issue, index) => [
        `<span class="bt-severity ${safe(issue.severity)}">${safe(issue.severity)}</span>`, safe(issue.rule_id), issue.asset_code === '—' ? '—' : assetLink(issue.asset_code),
        `${safe(issue.title)}<div class="bt-subline">${safe(issue.detail)}</div>`, `<span class="mono">${safe(issue.evidence)}</span>`,
        `${safe(issue.suggestion)}<div class="bt-subline">Limit: ${safe(issue.limits)}</div>`,
        ['DQ-002','DQ-006'].includes(issue.rule_id) ? `<button class="bt-btn small" data-bt-action="close-link" data-issue-index="${index}">Guided correction</button>` : chip('Review evidence', 'neutral')
      ]);
      page.innerHTML = `
        ${pageHead('Quality & corrections', 'Quality rules identify inconsistencies in passports, component links and event history. A rule match is evidence to review, not proof of misconduct.', '<button class="bt-btn primary" id="wf-review">Review evidence</button>')}
        ${Workflows.banner('Review required',high+' high priority','Check source records before correction.')}
        <section class="bt-kpis">${cardKpi('Open findings', fmtNum(issues.length), 'Current rule matches', '◇')}${cardKpi('High severity', fmtNum(high), 'Requires review', '!')}${cardKpi('Medium severity', fmtNum(medium), 'Requires review', '△')}${cardKpi('Rules evaluated', fmtNum(rules.length), 'Explicit data-quality checks', '✓')}</section>
        ${panel('Review queue', 'Each finding includes the rule ID, affected asset, evidence, a suggested next step and known limitations.', simpleTable(['Severity', 'Rule', 'Asset', 'Finding', 'Evidence', 'Suggested action and limitation', 'Available action'], issueRows, 'No quality findings match the current dataset.'))}
        <div class="bt-spacer-14"></div>
        ${panel('Rule catalogue', 'Rules run against the current database. SQL definitions are available in the SQL lab via the architecture section.', simpleTable(['Rule ID', 'Severity', 'Rule description', 'Current matches', 'Rule limitation'], ruleRows, 'No rule definitions are available.'))}
        ${userFootnote()}`;
      el('#wf-review',page).onclick = () => {
        const target=el('.bt-panel',page);
        target.tabIndex=-1;
        target.focus();
        target.scrollIntoView({block:'start'});
      };
    } catch (error) { page.innerHTML = errorBox(error); }
  };

  /* The existing Architecture Lab remains active: it reads the real sqlite_master,
     runs the read-only SQL sandbox, and displays the committed benchmark artifact. */

  document.addEventListener('click', async event => {
    const button = event.target.closest('[data-bt-action]');
    if (!button) return;
    const action = button.dataset.btAction;
    try {
      if (action === 'close-dialog') el('#dlg')?.close();
      else if (action === 'event') eventDialog(button.dataset.code || '');
      else if (action === 'diagnostic') diagnosticDialog(button.dataset.code || '');
      else if (action === 'transfer') await transferDialog(button.dataset.code || '');
      else if (action === 'passport') passportDialog(await api('/api/lineage/' + encodeURIComponent(button.dataset.code)));
      else if (action === 'audit-json') {
        const result=await api('/api/audit/verify');
        const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));const link=document.createElement('a');link.href=url;link.download='batterytrace-audit.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
      }
      else if (action === 'verify') {
        button.disabled = true;
        const result = await api('/api/audit/verify');
        showVerification(result, el('#bt-ledger-verification'));
        flash(result.ok ? `Hash chain verified (${result.checked} events).` : `Hash chain failed at event #${result.first_bad_event_id}.`, result.ok ? 'ok' : 'bad');
        button.disabled = false;
      } else if (action === 'asset-page') {
        state.assetOffset = Math.max(0, state.assetOffset + Number(button.dataset.dir) * 25);
        const form = el('#bt-asset-filters');
        await loadAssets(el('#page'), form ? Object.fromEntries(new FormData(form).entries()) : {});
      } else if (action === 'event-page') {
        state.eventOffset = Math.max(0, state.eventOffset + Number(button.dataset.dir) * 25);
        const form = el('#bt-ledger-filters');
        await loadEvents(el('#page'), form ? Object.fromEntries(new FormData(form).entries()) : {});
      } else if (action === 'event-detail') {
        const row = (state.eventRows || []).find(item => String(item.event_id) === button.dataset.eventId);
        if (!row) return;
        const detail = await api('/api/events?limit=200&q=' + encodeURIComponent(row.asset_code));
        const chosen = detail.items.find(item => String(item.event_id) === button.dataset.eventId);
        if (!chosen) return;
        openDialog('Lifecycle event details', `<div class="bt-field full"><label>Asset / event</label><b>${assetLink(chosen.asset_code)} · ${safe(chosen.event_type)}</b></div><div class="bt-field"><label>Event date</label><b>${dateOnly(chosen.event_at)}</b></div><div class="bt-field"><label>Actor</label><b>${safe(chosen.actor_id || '—')} · ${safe(chosen.actor_role || '')}</b></div><div class="bt-field full"><label>Organisation / location</label><b>${safe(chosen.organization)} · ${safe(chosen.location)}</b></div><div class="bt-field full"><label>Evidence status / reference</label><b>${safe(chosen.evidence_status)} · ${safe(chosen.evidence_ref || 'No reference')}</b></div><div class="bt-field full"><label>Notes</label><p>${safe(chosen.notes || 'No notes recorded.')}</p></div><div class="bt-field full"><label>Previous hash</label><p class="bt-hash">${safe(chosen.prev_hash)}</p></div><div class="bt-field full"><label>Event hash</label><p class="bt-hash">${safe(chosen.event_hash)}</p></div>`, 'Close', async () => {});
        const dlgForm = el('#bt-action-form');
        if (dlgForm) dlgForm.addEventListener('submit', e => e.preventDefault(), { once: true });
        const submit = el('#bt-dialog-submit'); if (submit) submit.style.display = 'none';
      } else if (action === 'close-link') await closeLinkDialog(Number(button.dataset.issueIndex));
      else if (action === 'recall-json' && state.lastRecall) {
        const url = URL.createObjectURL(new Blob([JSON.stringify(state.lastRecall.report, null, 2)], { type: 'application/json' }));
        const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'batterytrace-recall.json'; anchor.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }
    } catch (error) {
      flash(error.message || 'The requested action failed.', 'bad');
      if (button) button.disabled = false;
    }
  });

  // Fix page names in the shared router without changing its route contract.
  if (typeof ROUTES !== 'undefined') {
    ROUTES.overview = ['Overview', 'A live read of the local battery lifecycle dataset.'];
    ROUTES.assets = ['Asset registry', 'Search and inspect tracked assets.'];
    ROUTES.lineage = ['Passport & lineage', 'Passport history, diagnostics and recorded relationships.'];
    ROUTES.recall = ['Recall & trace', 'Trace an asset or batch through recorded relationships.'];
    ROUTES.ledger = ['Ledger & audit', 'Chronological events and SHA-256 chain verification.'];
    ROUTES.quality = ['Quality & corrections', 'Inspect rule matches and available corrective actions.'];
    ROUTES.lab = ['System & data model', 'Inspect the database schema, SQL examples and experiments.'];
  }
})();
