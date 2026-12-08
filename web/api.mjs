export async function request(path, query={}, options={}) {
  const response=await fetch(path+'?'+new URLSearchParams(query),options);
  const data=await response.json();
  if (!response.ok) throw Object.assign(new Error(data.error||'request failed'),{status:response.status,data});
  return data;
}
export const workspaces=()=>request('/api/workspaces');
export const documents=(workspace,q)=>request('/api/documents',{workspace,q});
export const document=(workspace,id)=>request('/api/document',{workspace,id});
export const review=(workspace,id,body)=>request('/api/review',{workspace,id},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
