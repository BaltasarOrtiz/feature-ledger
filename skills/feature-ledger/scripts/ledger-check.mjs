#!/usr/bin/env node
// ledger-check.mjs - lint a feature ledger. Zero dependencies, Node 18+.
//
//   node ledger-check.mjs <ledger.md> [more.md ...] [--strict] [--json]
//
// Exit codes: 0 ok, 1 errors (or warnings with --strict), 2 usage.
// The rules are documented in references/ledger-format.md.

import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const SECTIONS = ['specs', 'tasks', 'log'];
const STATUSES = ['pending', 'in progress', 'in_progress', 'done', 'blocked', 'dropped'];

function splitSections(text) {
  const lines = text.replace(/\r\n/g, '\n').split('\n');
  const parts = { header: [], specs: [], tasks: [], log: [] };
  const order = [];
  let current = 'header';
  let fence = false;
  for (const line of lines) {
    if (/^\s*```/.test(line)) fence = !fence;
    const heading = !fence && /^##\s+(.+?)\s*$/.exec(line);
    if (heading && SECTIONS.includes(heading[1].toLowerCase())) {
      current = heading[1].toLowerCase();
      order.push(current);
      continue;
    }
    parts[current].push(line);
  }
  return { parts, order };
}

function blocks(lines, re) {
  const out = [];
  for (const line of lines) {
    const m = re.exec(line);
    if (m) out.push({ id: Number(m[1]), text: line });
    else if (out.length) out[out.length - 1].text += `\n${line}`;
  }
  return out;
}

function checkSequence(items, label, errors) {
  const seen = new Set();
  items.forEach((item, index) => {
    if (seen.has(item.id)) errors.push(`${label}${item.id} is defined more than once`);
    seen.add(item.id);
    if (item.id !== index + 1 && !errors.some((e) => e.startsWith(`${label} numbering`))) {
      errors.push(`${label} numbering must be sequential from 1 (found ${label}${item.id} at position ${index + 1})`);
    }
  });
}

function specRefs(text) {
  const refs = new Set();
  const re = /\bS(\d+)(?:\s*[-–]\s*S?(\d+))?/g;
  let m;
  while ((m = re.exec(text))) {
    const from = Number(m[1]);
    const to = m[2] ? Number(m[2]) : from;
    for (let n = from; n <= Math.max(from, to) && n - from < 200; n += 1) refs.add(n);
  }
  return refs;
}

export function checkLedger(text) {
  const errors = [];
  const warnings = [];
  const { parts, order } = splitSections(text);

  if (!/^#\s+\S/.test(text.replace(/^﻿/, ''))) errors.push('the first line must be a "# Title" heading');
  if (order.join(',') !== SECTIONS.join(',')) {
    errors.push(`sections must be "## Specs", "## Tasks", "## Log" in that order (found: ${order.join(', ') || 'none'})`);
  }

  const header = parts.header.join('\n');
  for (const key of ['Objective:', 'Branch:', 'Delivery:', 'Test runner:']) {
    if (!new RegExp(`^${key}`, 'm').test(header) && !new RegExp(`\\.\\s*${key}`).test(header)) {
      warnings.push(`header is missing "${key}"`);
    }
  }

  const specs = blocks(parts.specs, /^S(\d+)\./);
  const tasks = blocks(parts.tasks, /^T(\d+)\./);
  const logs = blocks(parts.log, /^L(\d+)\b/);
  checkSequence(specs, 'S', errors);
  checkSequence(tasks, 'T', errors);
  checkSequence(logs, 'L', errors);

  const specIds = new Set(specs.map((s) => s.id));
  const covered = new Set();
  for (const task of tasks) {
    const label = `T${task.id}`;
    const refs = specRefs(task.text.replace(/^T\d+\./, ''));
    if (refs.size === 0) warnings.push(`${label} does not link any spec`);
    for (const ref of refs) {
      if (!specIds.has(ref)) errors.push(`${label} references S${ref}, which does not exist`);
      else covered.add(ref);
    }
    const status = /Status:\s*(in progress|in_progress|pending|done|blocked|dropped)\b/i.exec(task.text);
    if (!status) errors.push(`${label} has no "Status:" (one of ${STATUSES.join(', ')})`);
    else if (status[1].toLowerCase() === 'done' && !/`[0-9a-f]{7,40}`/.test(task.text)) {
      errors.push(`${label} is done but carries no commit hash in backticks`);
    }
    if (!/Route:\s*(inline|delegated)\b/i.test(task.text)) warnings.push(`${label} has no "Route: inline|delegated"`);
  }
  for (const spec of specs) {
    if (!covered.has(spec.id) && tasks.length) warnings.push(`S${spec.id} is not linked from any task`);
  }

  const first = logs.find((l) => l.id === 1);
  if (!first) errors.push('the Log must start with L1, the user request');
  else if (!/verbatim/i.test(first.text)) warnings.push('L1 should be labeled "(user request, verbatim)"');

  return { errors, warnings };
}

function main(argv) {
  const strict = argv.includes('--strict');
  const asJson = argv.includes('--json');
  const files = argv.filter((a) => !a.startsWith('--'));
  if (files.length === 0) {
    console.error('usage: ledger-check.mjs <ledger.md> [more.md ...] [--strict] [--json]');
    return 2;
  }
  let failed = false;
  const report = {};
  for (const file of files) {
    let result;
    try {
      result = checkLedger(readFileSync(file, 'utf8'));
    } catch (err) {
      result = { errors: [`cannot read file: ${err.message}`], warnings: [] };
    }
    report[file] = result;
    if (result.errors.length || (strict && result.warnings.length)) failed = true;
    if (!asJson) {
      const tag = result.errors.length ? 'FAIL' : result.warnings.length ? 'WARN' : 'OK';
      console.log(`${tag}  ${file}`);
      for (const e of result.errors) console.log(`  error:   ${e}`);
      for (const w of result.warnings) console.log(`  warning: ${w}`);
    }
  }
  if (asJson) console.log(JSON.stringify(report, null, 2));
  return failed ? 1 : 0;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) process.exit(main(process.argv.slice(2)));
