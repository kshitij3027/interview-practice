export async function request(path,method='GET',body){
  const res=await fetch(path,{method,headers:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});
  const data=await res.json();
  if(!res.ok){const e=new Error(data.error||'Request failed');e.status=res.status;e.data=data;throw e;}
  return data;
}
