import {api} from './api.mjs';
const $ = id => document.getElementById(id);
const state = {labs: [], lab: '', q: '', rows: [], generation: 0};
const status = msg => { $('status').textContent = msg; };
function cell(row, text) {
  const td = row.insertCell(); td.textContent = text; return td;
}
function render() {
  $('rows').replaceChildren();
  for (const item of state.rows) {
    const row = $('rows').insertRow();
    cell(row, item.id); cell(row, item.station); cell(row, [item.barcode, ...item.aliases].join(' / ')); cell(row, item.revision);
    const td = cell(row, '');
    const input = document.createElement('input'); input.value = item.note; input.maxLength = 240;
    input.setAttribute('aria-label', `Note for ${item.id}`);
    const save = document.createElement('button'); save.textContent = 'Save';
    td.append(input, save);
    save.onclick = async () => {
      const lab = state.lab, generation = state.generation;
      save.disabled = true;
      try {
        await api.note(lab, {id: item.id, revision: item.revision, note: input.value});
        if (lab === state.lab && generation === state.generation) await load();
      } catch (e) {
        if (lab === state.lab && generation === state.generation) status(e.message);
      } finally { save.disabled = false; }
    };
  }
}
async function load() {
  const generation = ++state.generation;
  state.rows = []; render(); status('Loading…');
  try {
    const rows = await api.inventory(state.lab, state.q);
    if (generation !== state.generation) return;
    state.rows = rows; render(); status(`${rows.length} specimens`);
  } catch (e) { if (generation === state.generation) status(e.message); }
}
$('lab').onchange = () => { state.lab = $('lab').value; load(); };
$('search').oninput = () => { state.q = $('search').value; load(); };
$('refresh').onclick = load;
(async () => {
  try {
    state.labs = await api.labs();
    for (const lab of state.labs) $('lab').add(new Option(lab.name, lab.id));
    state.lab = $('lab').value;
    await load();
  } catch (e) { status(e.message); }
})();
