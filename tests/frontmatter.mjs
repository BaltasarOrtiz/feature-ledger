// Validates every skills/*/SKILL.md frontmatter. Zero dependencies, Node 18+.
// Rules follow the Agent Skills convention: name equals folder, kebab-case <= 64, description <= 1024.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../skills/', import.meta.url));
let failures = 0;
const fail = (skill, msg) => {
  failures += 1;
  console.error(`FAIL ${skill}: ${msg}`);
};

function parseFrontmatter(text) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/.exec(text);
  if (!m) return null;
  const fields = {};
  const lines = m[1].split(/\r?\n/);
  for (let i = 0; i < lines.length; i += 1) {
    const kv = /^([A-Za-z_-]+):\s*(.*)$/.exec(lines[i]);
    if (!kv) continue;
    let value = kv[2];
    if (/^[>|][+-]?$/.test(value)) {
      const parts = [];
      while (i + 1 < lines.length && /^\s+\S/.test(lines[i + 1])) parts.push(lines[(i += 1)].trim());
      value = parts.join(' ');
    }
    fields[kv[1]] = value.replace(/^["']|["']$/g, '');
  }
  return fields;
}

for (const skill of readdirSync(root, { withFileTypes: true }).filter((d) => d.isDirectory())) {
  const file = join(root, skill.name, 'SKILL.md');
  if (!existsSync(file)) {
    fail(skill.name, 'missing SKILL.md');
    continue;
  }
  const fm = parseFrontmatter(readFileSync(file, 'utf8'));
  if (!fm) {
    fail(skill.name, 'no frontmatter block');
    continue;
  }
  if (fm.name !== skill.name) fail(skill.name, `name "${fm.name}" must equal the folder name`);
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(fm.name ?? '') || (fm.name ?? '').length > 64) {
    fail(skill.name, 'name must be kebab-case and at most 64 characters');
  }
  if (!fm.description) fail(skill.name, 'description is required');
  else if (fm.description.length > 1024) fail(skill.name, `description is ${fm.description.length} chars (max 1024)`);
  if (failures === 0) console.log(`OK   ${skill.name} (description ${fm.description.length} chars)`);
}

process.exit(failures ? 1 : 0);
