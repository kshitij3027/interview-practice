export async function request(path, params = {}, body) {
  const url = path + '?' + new URLSearchParams(params);
  const res = await fetch(url, body === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  const data = await res.json();
  if (!res.ok) throw Object.assign(new Error(data.error || 'Request failed'), {status:res.status});
  return data;
}
