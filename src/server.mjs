import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { createStore } from './store.mjs';
import { DomainError, getSite, listSites, log, publish } from './domain.mjs';
const assets = {'/':['index.html','text/html'],'/app.mjs':['app.mjs','text/javascript'],'/api.mjs':['api.mjs','text/javascript'],'/style.css':['style.css','text/css']};
function json(res,status,data) {
  res.writeHead(status,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'});
  res.end(JSON.stringify(data));
}
async function body(req) {
  let text = '';
  for await (const chunk of req.setEncoding('utf8')) {
    text += chunk;
    if (text.length > 65536) throw new DomainError(400,'Body too large');
  }
  try { return JSON.parse(text); } catch { throw new DomainError(400,'Invalid JSON'); }
}
export function app(store = createStore()) {
  return createServer(async (req,res) => {
    try {
      const {pathname,searchParams:p} = new URL(req.url,'http://localhost');
      if (req.method === 'GET' && Object.hasOwn(assets,pathname)) {
        const [file,type] = assets[pathname];
        const data = await readFile(new URL('../web/'+file,import.meta.url));
        res.writeHead(200,{'content-type':type+'; charset=utf-8'}); return res.end(data);
      }
      if (req.method === 'GET' && pathname === '/api/sites') return json(res,200,listSites(store));
      if (pathname === '/api/log' && req.method === 'GET') return json(res,200,log(getSite(store,p.get('site')),p.get('q') ?? ''));
      if (pathname === '/api/publish' && req.method === 'POST') {
        const site = getSite(store,p.get('site'));
        return json(res,201,publish(site,await body(req)));
      }
      return json(res,404,{error:'Not found'});
    } catch (e) {
      if (!(e instanceof DomainError)) console.error(e);
      return json(res,e instanceof DomainError ? e.status : 500,{error:e instanceof DomainError ? e.message : 'Server error'});
    }
  });
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  app().listen(8080,'127.0.0.1',()=>console.log('ShiftWire: http://127.0.0.1:8080'));
}
