# AGENTS.md

Instructions for any coding agent working in this repository or using the skill it ships.

## Using the skill

The skill is `skills/feature-ledger/`. Entry point: `skills/feature-ledger/SKILL.md`. Read it fully,
then load only the reference files its phases point to. Scripts need Node 18+ and no dependencies.

## Working on this repository

- The deliverable is markdown and two zero-dependency Node scripts. Keep both free of
  harness-specific assumptions: no tool names, no vendor paths outside `harness-adaptation.md`.
- `SKILL.md` frontmatter: `name` equals the folder name, lowercase kebab-case, at most 64 characters;
  `description` at most 1024 characters and states what the skill does and when to use it.
- Keep `SKILL.md` short. Detail belongs in `references/`.
- Run before committing: `node tests/frontmatter.mjs && node --test`.
- A change to the ledger grammar updates, in the same commit: `references/ledger-format.md`,
  `scripts/ledger-check.mjs`, `assets/ledger-template.md`, the example, and the tests.
- Version bump: `SKILL.md` `metadata.version`, `.claude-plugin/marketplace.json`,
  `.codex-plugin/plugin.json`, `CHANGELOG.md`.
- Commits: Conventional Commits, one work unit each. No push or release without the owner's word.
