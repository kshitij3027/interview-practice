export const categories = ['safety', 'quality', 'maintenance'];
export class DomainError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}
export function getSite(store, id) {
  const site = store.get(id);
  if (!site) throw new DomainError(404, 'Site not found');
  return site;
}
export function listSites(store) {
  return [...store.values()].map(({id,name,readers}) => ({id,name,readers}));
}
export function log(site, q = '') {
  const term = q.trim().toLowerCase();
  return site.notices.filter(n => n.message.toLowerCase().includes(term)).sort((a,b) => b.seq-a.seq);
}
export function publish(site, body) {
  const {category, message, occurredAt, audience} = body ?? {};
  if (!categories.includes(category) || typeof message !== 'string' || !message.trim() || message.length > 500) throw new DomainError(400, 'Invalid category or message');
  if (typeof occurredAt !== 'string' || !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(occurredAt) || !Number.isFinite(Date.parse(occurredAt)) || new Date(occurredAt).toISOString().replace('.000Z','Z') !== occurredAt) throw new DomainError(400, 'Invalid occurrence time');
  const roles = new Set(site.readers.map(r => r.role));
  if (!Array.isArray(audience) || audience.some(r => !roles.has(r)) || new Set(audience).size !== audience.length) throw new DomainError(400, 'Invalid audience');
  const seq = site.notices.reduce((max,n) => Math.max(max,n.seq),0)+1;
  const notice = {id:'n-'+seq,seq,category,message:message.trim(),occurredAt,audience:[...audience]};
  site.notices.push(notice);
  return notice;
}
