const $ = (selector) => document.querySelector(selector);
const pretty = (value) => JSON.stringify(value, null, 2);
const esc = (value) => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
let lastAssessment = null;
function toast(message) { const el = $('#toast'); el.textContent = message; el.classList.add('show'); setTimeout(() => el.classList.remove('show'), 2600); }
async function api(path, options = {}) {
  if (options.body) options = {...options, headers: {'Content-Type':'application/json'}, body: JSON.stringify(options.body)};
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || response.statusText);
  return data;
}
function formData(form) { return Object.fromEntries(new FormData(form)); }
function output(selector, value) { const el = $(selector); el.classList.remove('empty'); el.innerHTML = ''; el.textContent = typeof value === 'string' ? value : pretty(value); }
function showError(error) { toast(error.message); console.error(error); }

async function loadAssets() {
  const data = await api('/api/assets');
  $('#reference-options').innerHTML = '<option value="">None — text only</option>' + data.items.map(a => `<option value="${esc(a.id)}">${esc(a.id)} · ${esc(a.title)}</option>`).join('');
}
$('#creative-form').addEventListener('submit', async event => {
  event.preventDefault();
  try {
    const result = await api('/api/creative/generate', {method:'POST', body:formData(event.target)});
    const c = result.concept;
    $('#creative-result').innerHTML = `<div class="concept-card"><span class="badge">${esc(c.adapter)}</span><h3>${esc(c.title)}</h3><p>${esc(c.narrative)}</p><b>${esc(c.concept_id)}</b><div class="swatches">${result.material_preview.map(m => `<div class="swatch" title="${esc(m.material)}" style="background:${m.preview_css}"></div>`).join('')}</div><pre>${esc(pretty(result.series_extensions))}</pre></div>`;
    $('[name=design_id]').value = c.concept_id;
  } catch (e) { showError(e); }
});
$('#asset-form').addEventListener('submit', async event => {
  event.preventDefault();
  try { const body = formData(event.target); body.tags = body.tags.split(',').map(x => x.trim()); body.modality = 'text'; body.industry = 'cross_industry'; const result = await api('/api/assets', {method:'POST',body}); output('#asset-result',result); await loadAssets(); toast('Authorized synthetic asset registered'); } catch(e) { showError(e); }
});
$('#search-form').addEventListener('submit', async event => {
  event.preventDefault(); const data = formData(event.target);
  try { const result = await api('/api/assets/search?' + new URLSearchParams(data)); output('#asset-result', result); } catch(e) { showError(e); }
});
async function loadConcepts() { const data = await api('/api/manufacturability/concepts'); $('#concept-select').innerHTML = data.items.map(c => `<option value="${c.concept_id}">${c.concept_id} · ${c.name} · expected ${c.expected}</option>`).join(''); }
$('#evaluate').addEventListener('click', async () => { try { lastAssessment = await api('/api/manufacturability/evaluate',{method:'POST',body:{concept_id:$('#concept-select').value}}); output('#manufacturing-result',lastAssessment); } catch(e){showError(e);} });
$('#review').addEventListener('click', async () => { try { if(!lastAssessment || lastAssessment.concept_id!==$('#concept-select').value) lastAssessment=await api('/api/manufacturability/evaluate',{method:'POST',body:{concept_id:$('#concept-select').value}}); const body={concept_id:$('#concept-select').value,decision:lastAssessment.ai_assessment.status==='not_manufacturable'?'rejected':'approved',reviewer_role:'synthetic craft reviewer',note:'Reviewed against the same YAML capability envelope; synthetic demo only.'}; lastAssessment=await api('/api/manufacturability/review',{method:'POST',body}); output('#manufacturing-result',lastAssessment); }catch(e){showError(e);} });
async function loadOrders() { const data=await api('/api/orders'); const old=$('#order-select').value; $('#order-select').innerHTML=data.items.map(o=>`<option value="${o.id}">${o.id} · ${o.status}</option>`).join(''); if(data.items.some(o=>o.id===old)) $('#order-select').value=old; if(data.items.length) output('#order-result',await api('/api/orders/'+$('#order-select').value)); }
$('#order-select').addEventListener('change',loadOrders);
$('#order-form').addEventListener('submit',async event=>{event.preventDefault();try{const body=formData(event.target);body.quantity=Number(body.quantity);body.unit_price_cents=Number(body.unit_price_cents);const order=await api('/api/orders',{method:'POST',body});output('#order-result',order);await loadOrders();$('#order-select').value=order.id;output('#order-result',order);toast('Pre-sale order placed');}catch(e){showError(e);}});
const next={'ORDER_PLACED':'CRAFT_WORK_ORDER','CRAFT_WORK_ORDER':'DISPATCHED','DISPATCHED':'QUALITY_CONTROL','QUALITY_CONTROL':'SHIPPED','SHIPPED':'REVENUE_SHARED'};
async function selectedOrder(){return api('/api/orders/'+$('#order-select').value);}
$('#advance').addEventListener('click',async()=>{try{const o=await selectedOrder();if(!next[o.status])throw new Error('No happy-path transition from '+o.status);const result=await api(`/api/orders/${o.id}/transition`,{method:'POST',body:{to:next[o.status]}});output('#order-result',result);await loadOrders();}catch(e){showError(e);}});
$('#complete').addEventListener('click',async()=>{try{let o=await selectedOrder();while(next[o.status]){o=await api(`/api/orders/${o.id}/transition`,{method:'POST',body:{to:next[o.status]}});}output('#order-result',o);await loadOrders();toast('Order, dispatch, QC, shipment and shares complete');}catch(e){showError(e);}});
$('#refund').addEventListener('click',async()=>{try{const id=$('#order-select').value;output('#order-result',await api(`/api/orders/${id}/refund`,{method:'POST',body:{reason:'Synthetic customer cancellation'}}));await loadOrders();}catch(e){showError(e);}});
$('#dispute').addEventListener('click',async()=>{try{const id=$('#order-select').value;output('#order-result',await api(`/api/orders/${id}/dispute`,{method:'POST',body:{reason:'Synthetic surface-finish dispute'}}));await loadOrders();}catch(e){showError(e);}});
$('#resolve').addEventListener('click',async()=>{try{const id=$('#order-select').value;output('#order-result',await api(`/api/orders/${id}/resolve`,{method:'POST',body:{resolution:'quality_control',note:'Synthetic reinspection requested'}}));await loadOrders();}catch(e){showError(e);}});
$('#run-agent').addEventListener('click',async()=>{try{const industry=$('#industry').value,task=$('#agent-task').value;const knowledge=await api(`/api/enterprise/${industry}/knowledge?q=${encodeURIComponent(task)}`);const agent=await api(`/api/enterprise/${industry}/agent`,{method:'POST',body:{task}});const workflow=await api(`/api/enterprise/${industry}/workflow`,{method:'POST',body:{trigger:'new_design'}});output('#enterprise-result',{knowledge,agent,workflow});}catch(e){showError(e);}});
async function loadCRM(){const data=await api('/api/crm/inquiries');output('#crm-result',data);}
$('#inquiry-form').addEventListener('submit',async event=>{event.preventDefault();try{const inquiry=await api('/api/growth/inquiries',{method:'POST',body:formData(event.target)});await api(`/api/crm/inquiries/${inquiry.id}/advance`,{method:'POST',body:{}});await loadCRM();toast('Inquiry closed into CRM as contacted');}catch(e){showError(e);}});
async function init(){try{const health=await api('/api/health');$('#health').textContent=`Local API ${health.status} · all data synthetic`;await Promise.all([loadAssets(),loadConcepts(),loadOrders(),loadCRM()]);$('#search-form').dispatchEvent(new Event('submit'));const ip=await api('/api/ip/pipeline');output('#ip-result',{stages:ip.stages.map(s=>s.stage),review:ip.content_review.status,video:ip.final_cut.file});}catch(e){showError(e);}}
init();
