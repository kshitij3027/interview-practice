export async function request(path, {method='GET', body}={}) {
  const res=await fetch(path,{method,headers:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});
  const data=await res.json();
  if(!res.ok) throw Object.assign(new Error(data.error||`HTTP ${res.status}`),{status:res.status,data});
  return data;
}
export const scoped=(path,depot,params={})=>`${path}?${new URLSearchParams({depot,...params})}`;
