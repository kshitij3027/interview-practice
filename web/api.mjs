async function request(path, options){
 const res=await fetch(path,options); const data=await res.json();
 if(!res.ok) throw Object.assign(new Error(data.error || 'Request failed'),{status:res.status,data});
 return data;
}
const url=(path,id)=>path+'?'+new URLSearchParams({id});
export const campaigns=()=>request('/api/campaigns');
export const campaign=id=>request(url('/api/campaign',id));
export const saveDraft=(id,revision,draft)=>request(url('/api/draft',id),{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({revision,draft})});
