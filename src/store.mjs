import { readFileSync } from 'node:fs';
const seed = JSON.parse(readFileSync(new URL('../fixtures/sites.json', import.meta.url), 'utf8'));
export function createStore() {
  return new Map(structuredClone(seed).map(site => [site.id, site]));
}
