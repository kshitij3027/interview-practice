import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {load} from '../engine.mjs';

const fixture = () => JSON.parse(readFileSync(new URL('../fixtures/session.json', import.meta.url), 'utf8'));

test('fixture loads in arrival order', () => {
  const raw = fixture();
  assert.deepEqual(load(raw), raw);
});
test('empty input is valid', () => {
  assert.deepEqual(load({sites: [], operations: []}), {sites: [], operations: []});
});
test('duplicate site rejected', () => {
  const raw = fixture(); raw.sites.push(raw.sites[0]);
  assert.throws(() => load(raw), /invalid site/);
});
test('unknown site rejected', () => {
  const raw = fixture(); raw.operations[0].site = 'unknown';
  assert.throws(() => load(raw), /invalid operation/);
});
test('numeric strings and invalid windows rejected', () => {
  const a = fixture(); a.operations[0].delta = '-70';
  assert.throws(() => load(a), /invalid operation/);
  const b = fixture(); b.operations[3].end = b.operations[3].start;
  assert.throws(() => load(b), /invalid operation/);
});
test('CLI emits parseable JSON lines', () => {
  const root = new URL('../', import.meta.url);
  const p = spawnSync(process.execPath, ['cli.mjs', 'fixtures/session.json'], {cwd: root, encoding: 'utf8'});
  assert.equal(p.status, 0, p.stderr);
  const lines = p.stdout.trim().split('\n');
  assert.ok(lines.length > 0);
  for (const line of lines) assert.equal(typeof JSON.parse(line), 'object');
});
