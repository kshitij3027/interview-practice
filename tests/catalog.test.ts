import test from 'node:test';
import assert from 'node:assert/strict';
import {Catalog} from '../src/catalog.ts';
import {basketRows,money} from '../public/basket.js';
test('active catalog sorted and searched',()=>{const c=new Catalog();assert.deepEqual(c.list('  steel ').products.map(p=>p.sku),['B-02']);assert.equal(c.list().products.length,5);});
test('price edit increments only for real change',()=>{const c=new Catalog();assert.equal(c.changePrice('B-01',{revision:1,priceCents:1299}).revision,1);assert.equal(c.changePrice('B-01',{revision:1,priceCents:0}).revision,2);assert.equal(c.list('B-01').products[0].priceCents,0);});
test('stale and inactive edits rejected',()=>{const c=new Catalog();c.changePrice('B-01',{revision:1,priceCents:1});assert.throws(()=>c.changePrice('B-01',{revision:1,priceCents:2}),{status:409});assert.throws(()=>c.changePrice('X-01',{revision:2,priceCents:1}),{status:404});});
test('invalid edits do not mutate',()=>{const c=new Catalog();for(const priceCents of [-1,1.5,true,'100'])assert.throws(()=>c.changePrice('B-01',{revision:1,priceCents}),{status:400});assert.equal(c.list().revision,1);});
test('basket keeps missing products distinct from free products',()=>{const rows=basketRows(new Map([['X-01',2],['G-01',1]]),new Catalog().list().products);assert.deepEqual(rows.map(r=>r.total),[0,null]);assert.equal(money(0),'$0.00');});
