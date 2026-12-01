import test from 'node:test';
import assert from 'node:assert/strict';
import {makeServer} from '../src/http.ts';
test('HTTP catalog and revision behavior',async()=>{
  const server=makeServer();await new Promise<void>(resolve=>server.listen(0,'127.0.0.1',resolve));
  const address=server.address();if(!address||typeof address==='string')throw Error('no address');const base=`http://127.0.0.1:${address.port}`;
  try{const data=await (await fetch(base+'/api/products?q=tea')).json();assert.equal(data.products[0].sku,'C-02');
    const patch=(body:unknown)=>fetch(base+'/api/products/C-02/price',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    assert.equal((await patch({revision:1,priceCents:500})).status,200);const stale=await patch({revision:1,priceCents:501});assert.equal(stale.status,409);assert.equal((await stale.json()).revision,2);
    assert.equal((await patch(null)).status,400);assert.equal((await fetch(base+'/')).status,200);assert.equal((await fetch(base+'/app.js')).status,200);assert.equal((await fetch(base+'/missing')).status,404);
  }finally{await new Promise<void>(resolve=>server.close(()=>resolve()));}
});
