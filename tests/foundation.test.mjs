import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {parse} from '../casemesh.mjs';
const fixture = () => JSON.parse(readFileSync(new URL('../fixtures/batch.json',import.meta.url),'utf8'));
const cli = (...args) => spawnSync(process.execPath,['cli.mjs',...args],{encoding:'utf8'});

test('fixture counts and original input preserved',()=>{
  const raw=fixture(), before=JSON.stringify(raw), b=parse(raw);
  assert.deepEqual([b.cases.length,b.links.length,b.queries.length],[8,9,11]);
  assert.equal(JSON.stringify(raw),before);
});
test('empty arrays accepted',()=>assert.deepEqual(parse({cases:[],links:[],queries:[]}),{cases:[],links:[],queries:[]}));
test('invalid references and numbers rejected',()=>{
  for(const change of [x=>x.cases[0].effort=true,x=>x.queries[0].peer='unknown',x=>x.links[0].end=x.links[0].start,x=>x.queries=null]){
    const x=fixture();change(x);assert.throws(()=>parse(x));
  }
});
test('conflicting link ID rejected',()=>{
  const x=fixture();x.links.push({...x.links[0],start:13});assert.throws(()=>parse(x),/conflicting/);
});
test('validate CLI',()=>{
  const r=cli('--validate','fixtures/batch.json');assert.equal(r.status,0);assert.deepEqual(JSON.parse(r.stdout),{cases:8,links:9,queries:11});
});
test('missing file produces no stdout',()=>{
  const r=cli('does-not-exist.json');assert.notEqual(r.status,0);assert.equal(r.stdout,'');
});
