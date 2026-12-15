export async function request(path, params={}, body) {
  const url = path+'?'+new URLSearchParams(params);
  const response = await fetch(url, body===undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok) throw Object.assign(new Error(data.error||'Request failed'),{status:response.status,data});
  return data;
}
