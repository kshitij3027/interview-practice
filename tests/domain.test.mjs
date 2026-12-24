import {test} from 'node:test';import assert from 'node:assert/strict';
import {createStore} from '../src/store.mjs';
import {workspace,account,search,editNote} from '../src/domain.mjs';
test('workspace search and local ids',()=>{const s=createStore();assert.equal(search(workspace(s,'west'),'blue').length,1);assert.equal(account(workspace(s,'east'),'a1').name,'Alpine Cargo');assert.throws(()=>account(workspace(s,'east'),'a2'),{status:404});});
test('note updates preserve overrides and policy revision',()=>{const w=createStore().get('west');const old=structuredClone(account(w,'a1').overrides);assert.equal(editNote(w,'a1',{note:'new',revision:2}).revision,3);assert.deepEqual(account(w,'a1').overrides,old);assert.equal(w.policyRevision,3);assert.equal(editNote(w,'a1',{note:'new',revision:3}).revision,3);assert.throws(()=>editNote(w,'a1',{note:'stale',revision:2}),{status:409});});
