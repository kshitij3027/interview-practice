import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { readFileSync } from 'node:fs';
import { Catalog,HttpError } from './catalog.ts';
const assets:Record<string,string>={'/':'index.html','/app.js':'app.js','/api.js':'api.js','/basket.js':'basket.js','/style.css':'style.css'};
function json(res:ServerResponse,status:number,data:unknown){
  res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'});res.end(JSON.stringify(data));
}
export async function readBody(req:IncomingMessage):Promise<Record<string,unknown>>{
  let raw='';
  for await(const chunk of req){raw+=chunk;if(raw.length>100000)throw new HttpError(400,'Body too large');}
  try {const data=JSON.parse(raw);if(!data||Array.isArray(data)||typeof data!=='object')throw Error();return data;}catch{throw new HttpError(400,'Invalid JSON object');}
}
export function makeServer(catalog=new Catalog()){
  return createServer(async(req,res)=>{
    try{
      const url=new URL(req.url||'/','http://localhost');const path=url.pathname;
      if(req.method==='GET'&&path==='/api/products')return json(res,200,catalog.list(url.searchParams.get('q')||''));
      const match=path.match(/^\/api\/products\/([^/]+)\/price$/);
      if(req.method==='PATCH'&&match)return json(res,200,catalog.changePrice(decodeURIComponent(match[1]),await readBody(req)));
      if(req.method==='GET'&&Object.hasOwn(assets,path)){
        const file=assets[path];const mime=file.endsWith('.html')?'text/html':file.endsWith('.css')?'text/css':'text/javascript';
        res.writeHead(200,{'Content-Type':mime+'; charset=utf-8'});return res.end(readFileSync(new URL('../public/'+file,import.meta.url)));
      }
      return json(res,404,{error:'Not found'});
    }catch(e){if(e instanceof HttpError)return json(res,e.status,{error:e.message,...e.details});return json(res,500,{error:'Internal error'});}
  });
}
