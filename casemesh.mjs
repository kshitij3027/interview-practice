const isId = x => typeof x === 'string' && /^[A-Za-z0-9_-]{1,48}$/.test(x);
const isTime = x => Number.isSafeInteger(x) && x >= 1 && x <= 1e12;
const isEffort = x => Number.isSafeInteger(x) && x >= 1 && x <= 1e9;
const isRecord = x => x !== null && typeof x === 'object' && !Array.isArray(x);
function requireThat(ok, message) { if (!ok) throw new Error(message); }

export function parse(raw) {
  requireThat(isRecord(raw) && ['cases','links','queries'].every(k => Array.isArray(raw[k])), 'three arrays required');
  const ids = new Set();
  const cases = raw.cases.map((c,i) => {
    requireThat(isRecord(c) && isId(c.id) && isEffort(c.effort) && !ids.has(c.id), `invalid case ${i}`);
    ids.add(c.id);
    return {id:c.id, effort:c.effort};
  });
  const seen = new Map();
  const links = [];
  for (const [i,l] of raw.links.entries()) {
    requireThat(isRecord(l) && isId(l.id) && ids.has(l.a) && ids.has(l.b) && isTime(l.start) && (l.end == null || (isTime(l.end) && l.end > l.start)), `invalid link ${i}`);
    const [a,b] = l.a <= l.b ? [l.a,l.b] : [l.b,l.a];
    const clean = {id:l.id,a,b,start:l.start,end:l.end ?? null};
    const old = seen.get(l.id);
    if (old) {
      requireThat(old.a===a && old.b===b && old.start===clean.start && old.end===clean.end, `conflicting link ${l.id}`);
    } else {
      seen.set(l.id,clean);
      links.push(clean);
    }
  }
  const queries = raw.queries.map((q,i) => {
    requireThat(isRecord(q) && isId(q.id) && isTime(q.at) && ids.has(q.case) && ids.has(q.peer), `invalid query ${i}`);
    return {id:q.id,at:q.at,case:q.case,peer:q.peer};
  });
  return {cases,links,queries};
}

export function report(batch) {
  return null;
}
