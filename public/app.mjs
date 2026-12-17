import {api} from './api.mjs';
const $ = id => document.getElementById(id);
const state = {team:'', tickets:[], request:0};
function message(s) { $('status').textContent = s; }
function render() {
  $('rows').replaceChildren();
  for (const t of state.tickets) {
    const row = document.createElement('tr');
    for (const value of [t.id,t.subject,t.openedAt,t.firstResponseAt ?? 'Pending']) {
      const cell = row.insertCell(); cell.textContent = value;
    }
    const cell = row.insertCell(), input = document.createElement('input'), save = document.createElement('button');
    input.value = t.note; input.setAttribute('aria-label', `Note for ${t.id}`); save.textContent = 'Save';
    cell.append(input,save); const team = state.team;
    save.onclick = async () => {
      save.disabled = true;
      try { await api.note(team,t,input.value); if (state.team === team) await load(); }
      catch (e) { if (state.team === team) message(e.message); }
      finally { save.disabled = false; }
    };
    $('rows').append(row);
  }
}
async function load() {
  const request = ++state.request, team = state.team, q = $('search').value;
  message('Loading…'); state.tickets = []; render();
  try {
    const rows = await api.tickets(team,q);
    if (request !== state.request) return;
    state.tickets = rows; render(); message(`${rows.length} tickets`);
  } catch (e) { if (request === state.request) message(e.message); }
}
$('team').onchange = () => { state.team = $('team').value; load(); };
$('search').oninput = load; $('refresh').onclick = load;
async function init() {
  for (const t of await api.teams()) $('team').add(new Option(t.name,t.id));
  state.team = $('team').value; await load();
}
init().catch(e => message(e.message));
