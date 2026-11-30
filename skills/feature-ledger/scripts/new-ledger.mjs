#!/usr/bin/env node
// new-ledger.mjs - scaffold a feature ledger from assets/ledger-template.md. Node 18+, no dependencies.
//
//   node new-ledger.mjs <feature-name> [--dir odd/tasks] [--title "Readable title"]
//
// <feature-name> is kebab-case. Never overwrites an existing file.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const argv = process.argv.slice(2);
const flag = (name) => {
  const i = argv.indexOf(name);
  return i === -1 ? undefined : argv[i + 1];
};
const name = argv.find((a, i) => !a.startsWith('--') && !argv[i - 1]?.startsWith('--'));

if (!name || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name)) {
  console.error('usage: new-ledger.mjs <feature-name> [--dir odd/tasks] [--title "Readable title"]');
  console.error('<feature-name> must be kebab-case, e.g. csv-export');
  process.exit(2);
}

const dir = resolve(flag('--dir') ?? 'odd/tasks');
const target = join(dir, `${name}.md`);
if (existsSync(target)) {
  console.error(`refusing to overwrite ${target}`);
  process.exit(1);
}

const title = flag('--title') ?? name.replace(/-/g, ' ').replace(/^./, (c) => c.toUpperCase());
const template = join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'ledger-template.md');
mkdirSync(dir, { recursive: true });
writeFileSync(target, readFileSync(template, 'utf8').replaceAll('{{TITLE}}', title));
console.log(`created ${target}`);
console.log('next: fill the header and specs, then run ledger-check.mjs on it');
