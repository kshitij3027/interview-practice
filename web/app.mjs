import { api } from './api.mjs';
const $ = id => document.getElementById(id);
let sites = [], requestId = 0;
const status = text => { $('status').textContent = text; };
async function refreshLog() {
  const current = ++requestId;
  try {
    const rows = await api.log($('site').value,$('query').value);
    if (current !== requestId) return;
    $('log').replaceChildren(...rows.map(n => {
      const li = document.createElement('li');
      li.textContent = `${n.id} | ${n.occurredAt} | ${n.category} | ${n.message} | ${n.audience.join(', ') || 'Everyone'}`;
      return li;
    }));
  } catch(e) { if (current === requestId) status(e.message); }
}
function siteChanged() {
  const site = sites.find(s => s.id === $('site').value);
  if (!site) return;
  $('publish').elements.audience.replaceChildren(...[...new Set(site.readers.map(r=>r.role))].map(r=>new Option(r,r)));
  $('log').replaceChildren(); status(''); refreshLog();
}
$('site').addEventListener('change',siteChanged);
$('query').addEventListener('input',refreshLog);
$('reload').addEventListener('click',refreshLog);
$('publish').addEventListener('submit',async e => {
  e.preventDefault();
  const form = e.currentTarget, site = $('site').value, data = new FormData(form);
  const button = form.querySelector('button'); button.disabled = true;
  try {
    await api.publish(site,{category:data.get('category'),message:data.get('message'),occurredAt:data.get('occurredAt'),audience:data.getAll('audience')});
    if (site === $('site').value) { if (form.elements.message.value === data.get('message')) form.elements.message.value = ''; status('Published'); await refreshLog(); }
  } catch(error) { if (site === $('site').value) status(error.message); }
  finally { button.disabled = false; }
});
try {
  sites = await api.sites();
  $('site').replaceChildren(...sites.map(s=>new Option(s.name,s.id)));
  siteChanged();
} catch(e) { status(e.message); }
