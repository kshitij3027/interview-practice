import {readFileSync} from 'node:fs';
import {load, replay} from './engine.mjs';

try {
  if (process.argv.length !== 3) throw new Error('usage: node cli.mjs SESSION.json');
  const session = load(JSON.parse(readFileSync(process.argv[2], 'utf8')));
  for (const result of replay(session)) process.stdout.write(JSON.stringify(result) + '\n');
} catch (error) {
  process.stderr.write(error.message + '\n');
  process.exitCode = 1;
}
