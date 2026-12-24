export async function request(path,params={},body){
  const url=path+'?'+new URLSearchParams(params);
  const res=await fetch(url,body===undefined?{}:{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data=await res.json();if(!res.ok){const error=new Error(data.error||'Request failed');error.status=res.status;throw error;}return data;
}
