import {readFileSync} from 'node:fs';
import {parseAsset, validId} from './catalog.mjs';
import {reconcile} from './reconcile.mjs';
try {
  const raw = JSON.parse(readFileSync(process.argv[2] ?? 'fixtures/exports.json', 'utf8'));
  if (!Array.isArray(raw)) throw new Error('expected array');
  const results = raw.map(row => {
    let asset;
    try { asset = parseAsset(row); }
    catch { return {asset_id: validId(row?.asset_id) ? row.asset_id : null, status: 'invalid_asset'}; }
    return reconcile(asset);
  });
  console.log(JSON.stringify(results));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
