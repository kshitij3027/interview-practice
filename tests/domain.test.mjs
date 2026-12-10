import test from 'node:test';
import assert from 'node:assert/strict';
import {createStore} from '../src/store.mjs';
import {getSite,log,publish} from '../src/domain.mjs';
const sample = {category:'quality',message:'  Check fixture  ',occurredAt:'2026-12-10T05:30:00Z',audience:['operator']};
test('log uses publication order, not occurrence time',()=>{
  const north=getSite(createStore(),'north');
  assert.deepEqual(log(north).map(n=>n.seq),[7,6,5,4,3,2,1]);
  assert.deepEqual(log(north,' GUARD ').map(n=>n.id),['n-4','n-1']);
});
test('publish normalizes message and allocates site-local identity',()=>{
  const store=createStore(), north=getSite(store,'north');
  const row=publish(north,sample);
  assert.equal(row.id,'n-8'); assert.equal(row.message,'Check fixture'); assert.equal(log(north)[0].id,'n-8');
  assert.equal(getSite(store,'south').notices.length,2);
});
test('invalid publication never mutates the log',()=>{
  const north=getSite(createStore(),'north');
  for (const patch of [{occurredAt:'2026-02-30T00:00:00Z'},{audience:['visitor']},{audience:['operator','operator']},{message:'  '},{category:'misc'}]) {
    assert.throws(()=>publish(north,{...sample,...patch}),{status:400});
  }
  assert.equal(north.notices.length,7);
});
test('stores are independent',()=>{
  publish(getSite(createStore(),'north'),sample);
  assert.equal(getSite(createStore(),'north').notices.length,7);
});
