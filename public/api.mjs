async function request(path, options) {
  const res = await fetch(path, options);
  const body = await res.json();
  if (!res.ok) throw Object.assign(new Error(body.error || `HTTP ${res.status}`), {status: res.status});
  return body;
}
const query = params => new URLSearchParams(params).toString();
export const api = {
  labs: () => request('/api/labs'),
  inventory: (lab, q) => request('/api/inventory?' + query({lab, q})),
  note: (lab, body) => request('/api/note?' + query({lab}), {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})
};
