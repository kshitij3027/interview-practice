async function json(path, query = {}, body) {
  const url = path + '?' + new URLSearchParams(query);
  const res = await fetch(url, body === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data = await res.json();
  if (!res.ok) throw Object.assign(new Error(data.error || `HTTP ${res.status}`), {status:res.status});
  return data;
}
export const api = {
  teams: () => json('/api/teams'),
  tickets: (team,q) => json('/api/tickets',{team,q}),
  note: (team,ticket,note) => json('/api/note',{team},{id:ticket.id,revision:ticket.revision,note})
};
