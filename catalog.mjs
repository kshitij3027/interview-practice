export const validId = x => typeof x === 'string' && /^[A-Za-z0-9_-]{1,48}$/.test(x);
const integer = (x, max) => Number.isSafeInteger(x) && x >= 0 && x <= max;
const record = x => x !== null && typeof x === 'object' && !Array.isArray(x);
export function label(text) {
  return text.normalize('NFC').toLowerCase().replace(/[ \t\r\n]+/g, ' ').replace(/^ | $/g, '');
}
function exportRows(rows) {
  if (!Array.isArray(rows)) throw new Error('invalid export');
  let last = -1;
  const ids = new Set();
  return rows.map(row => {
    if (!record(row) || !validId(row.id) || ids.has(row.id) || !integer(row.start_ms, 1e12) || row.start_ms < last || typeof row.text !== 'string' || row.text.length > 256) throw new Error('invalid cue');
    last = row.start_ms;
    ids.add(row.id);
    return {id: row.id, start_ms: row.start_ms, text: row.text};
  });
}
export function parseAsset(raw) {
  if (!record(raw) || !validId(raw.asset_id) || !integer(raw.tolerance_ms, 60000)) throw new Error('invalid asset');
  return {asset_id: raw.asset_id, tolerance_ms: raw.tolerance_ms, previous: exportRows(raw.previous), current: exportRows(raw.current)};
}
