import {Fault,workspace,search,editNote} from './domain.mjs';
import {readFile} from 'node:fs/promises';
const assets={'/':['index.html','text/html'],'/app.mjs':['app.mjs','text/javascript'],'/api.mjs':['api.mjs','text/javascript']};
function json(res,status,data){res.writeHead(status,{'Content-Type':'application/json'});res.end(JSON.stringify(data));}
async function body(req){let s='';for await(const chunk of req){s+=chunk;if(s.length>65536)throw new Fault(400,'Body too large');}try{return JSON.parse(s);}catch{throw new Fault(400,'Invalid JSON');}}
export function handler(store){return async(req,res)=>{
  try{
    const {pathname,searchParams:p}=new URL(req.url,'http://localhost');const method=req.method;
    if(method==='GET'&&assets[pathname]){const [file,type]=assets[pathname];const data=await readFile(new URL('../web/'+file,import.meta.url));res.writeHead(200,{'Content-Type':type});return res.end(data);}
    if(method==='GET'&&pathname==='/api/workspaces')return json(res,200,store.list());
    if(!['/api/accounts','/api/note','/api/config'].includes(pathname))throw new Fault(404,'Unknown route');
    const w=workspace(store,p.get('workspace'));
    if(method==='GET'&&pathname==='/api/accounts')return json(res,200,search(w,p.get('q')||''));
    if(method==='GET'&&pathname==='/api/config')return json(res,200,{defaults:w.defaults,regions:w.regions,locked:w.locked,policyRevision:w.policyRevision});
    if(method==='PATCH'&&pathname==='/api/note')return json(res,200,editNote(w,p.get('id'),await body(req)));
    throw new Fault(404,'Unknown route');
  }catch(e){json(res,e.status||500,{error:e.status?e.message:'Server error'});}
};}
