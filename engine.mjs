const isId = v => typeof v === 'string' && /^[A-Za-z0-9_-]{1,48}$/.test(v);
const int = (v, low, high) => Number.isSafeInteger(v) && v >= low && v <= high;
const record = v => v !== null && typeof v === 'object' && !Array.isArray(v);
const minute = v => int(v, 0, 1e12);
const energy = v => int(v, -1e9, 1e9);

export function load(raw) {
  if (!record(raw) || !Array.isArray(raw.sites) || !Array.isArray(raw.operations)
      || raw.sites.length > 10000 || raw.operations.length > 200000) {
    throw new Error('invalid session');
  }
  const ids = new Set();
  const sites = raw.sites.map((s, i) => {
    if (!record(s) || !isId(s.id) || !energy(s.opening) || ids.has(s.id)) {
      throw new Error(`invalid site ${i}`);
    }
    ids.add(s.id);
    return {id: s.id, opening: s.opening};
  });
  const operations = raw.operations.map((o, i) => {
    const fail = () => { throw new Error(`invalid operation ${i}`); };
    if (!record(o) || !ids.has(o.site)) fail();
    const {kind, site} = o;
    if (kind === 'review') {
      const {id, start, end, floor} = o;
      if (!isId(id) || !minute(start) || !minute(end) || start >= end || !energy(floor)) fail();
      return {kind, site, id, start, end, floor};
    }
    if (kind !== 'set' && kind !== 'void') fail();
    const {dispatch, rev} = o;
    if (!isId(dispatch) || !int(rev, 1, 1e9)) fail();
    if (kind === 'void') return {kind, site, dispatch, rev};
    const {at, delta} = o;
    if (!minute(at) || !energy(delta)) fail();
    return {kind, site, dispatch, rev, at, delta};
  });
  return {sites, operations};
}

export function replay(session) {
  return [{status: 'not_implemented'}];
}
