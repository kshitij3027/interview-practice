import {test} from 'node:test';import assert from 'node:assert/strict';import {makeServer} from '../src/server.mjs';
test('live API and browser assets',async()=>{const s=makeServer();await new Promise(r=>s.listen(0,'127.0.0.1',r));const base=`http://127.0.0.1:${s.address().port}`;try{
  for(const path of ['/','/app.mjs','/api.mjs'])assert.equal((await fetch(base+path)).status,200);
  const get=async p=>(await fetch(base+p)).json();assert.equal((await get('/api/workspaces')).length,2);assert.equal((await get('/api/accounts?workspace=east')).length,1);assert.equal((await get('/api/config?workspace=west')).policyRevision,3);
  const patch=async revision=>fetch(base+'/api/note?workspace=west&id=a1',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({note:'updated',revision})});assert.equal((await patch(2)).status,200);assert.equal((await patch(2)).status,409);assert.equal((await get('/api/accounts?workspace=west'))[0].note,'updated');assert.equal((await fetch(base+'/api/accounts?workspace=missing')).status,404);
}finally{await new Promise(r=>s.close(r));}});
