import { readFileSync } from 'node:fs';
import test from 'node:test';
import assert from 'node:assert/strict';
import { checkLedger } from '../skills/feature-ledger/scripts/ledger-check.mjs';

const read = (p) => readFileSync(new URL(p, import.meta.url), 'utf8');
const example = read('../skills/feature-ledger/assets/examples/csv-export.md');

test('the worked example and the template are clean', () => {
  for (const p of ['../skills/feature-ledger/assets/examples/csv-export.md', '../skills/feature-ledger/assets/ledger-template.md']) {
    const r = checkLedger(read(p));
    assert.deepEqual(r, { errors: [], warnings: [] }, p);
  }
});

test('sections out of order are an error', () => {
  const swapped = example.replace('## Tasks', '## TMP').replace('## Log', '## Tasks').replace('## TMP', '## Log');
  assert.ok(checkLedger(swapped).errors.some((e) => e.includes('in that order')));
});

test('a done task without a commit hash is an error', () => {
  const r = checkLedger(example.replace('Status: done (`3f9a2c1`).', 'Status: done.'));
  assert.ok(r.errors.some((e) => e.startsWith('T1 is done but carries no commit hash')));
});

test('a task referencing a missing spec is an error', () => {
  const r = checkLedger(example.replace('T1. CSV field quoting. S2, S3, S4, S5.', 'T1. CSV field quoting. S2, S99.'));
  assert.ok(r.errors.some((e) => e.includes('S99, which does not exist')));
});

test('a task without a Status is an error', () => {
  const r = checkLedger(example.replace('Status: done (`b71d0e4`).', ''));
  assert.ok(r.errors.some((e) => e.startsWith('T2 has no "Status:"')));
});

test('spec numbering gaps are an error', () => {
  const r = checkLedger(example.replace('S4. Architecture', 'S9. Architecture'));
  assert.ok(r.errors.some((e) => e.includes('S numbering must be sequential')));
});

test('a missing L1 is an error and a non-verbatim L1 is a warning', () => {
  assert.ok(checkLedger(example.replace('L1 (user request, verbatim)', 'LX')).errors.some((e) => e.includes('L1')));
  assert.ok(checkLedger(example.replace('(user request, verbatim)', '(request)')).warnings.some((w) => w.includes('verbatim')));
});

test('a spec no task covers is a warning, not an error', () => {
  const r = checkLedger(example.replace('S2, S3, S4, S5.', 'S2, S4, S5.').replace('S5, S6, S7.', 'S5, S7.'));
  assert.equal(r.errors.length, 0);
  assert.ok(r.warnings.some((w) => w.startsWith('S3 is not linked')));
});
