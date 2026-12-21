import { readFileSync } from 'node:fs';
import { parse, report } from './casemesh.mjs';

try {
  const args = process.argv.slice(2);
  const validate = args[0] === '--validate';
  if (validate) args.shift();
  if (args.length !== 1) throw new Error('usage: node cli.mjs [--validate] batch.json');
  const batch = parse(JSON.parse(readFileSync(args[0], 'utf8')));
  let result;
  if (validate) result = {cases:batch.cases.length,links:batch.links.length,queries:batch.queries.length};
  else result = report(batch) ?? (batch.queries.length === 0 ? [] : {status:'not_implemented'});
  console.log(JSON.stringify(result));
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}
