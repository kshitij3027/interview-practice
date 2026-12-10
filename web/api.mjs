async function request(path, params = {}, options = {}) {
  const res = await fetch(path+'?'+new URLSearchParams(params),options);
  const data = await res.json();
  if (!res.ok) throw Object.assign(new Error(data.error ?? 'Request failed'),{status:res.status});
  return data;
}
export const api = {
  sites: () => request('/api/sites'),
  log: (site,q) => request('/api/log',{site,q}),
  publish: (site,notice) => request('/api/publish',{site},{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(notice)})
};
