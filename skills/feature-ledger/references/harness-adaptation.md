# Harness adaptation

The skill is written against three primitives that every coding agent has: **read and edit files**,
**run shell commands**, and **git**. Everything else is optional. This file maps the optional parts
so the same protocol runs in any harness.

## Capability map

| Skill needs | If your harness has it | If not |
|---|---|---|
| Ask one question and wait | Native question tool | Ask in plain text, then end the turn |
| Task list while working | Native todo or plan tool | Keep the Tasks section of the ledger as the list |
| Read-only exploration worker | Subagent, task or sidecar session | Explore yourself, in one bounded batch, and write down findings in Log L3 |
| Bounded writer for a task | Subagent with an edit surface | Write inline, following the ledger |
| Independent reviewer | Fresh subagent or second session | Hand the diff range and ledger to another agent or person; if none exists, say review was not independent |
| Persistent memory mirror | Any memory tool | The ledger file in git is the source of truth; skip the mirror |
| Run commands in the background | Background shell | Run in the foreground; keep output bounded (`--stat`, counts, `tail`) |
| No shell at all | n/a | Read-only mode only: produce the ledger text and the plan, do not claim execution |

## Delegating

Delegate only for a named reason, never for size alone:

- **Parallelism:** two or more independent units with disjoint edit surfaces, each several minutes
  of work. Launch together; one owner per file; the coordinator owns git.
- **Context:** the coordinator's context is nearly full. Pause and delegate the next bounded unit.
- **Independent verification:** a change that names a high-risk item gets a reviewer who did not
  write it.

A worker prompt contains: the ledger path, the task id, the linked specs, an explicit **allowed edit
surface** (exact paths or narrow globs, one per line), the test runner, the helpers it must reuse
for shared state, and the line "read the ledger down to `## Log` first". The worker returns the
observed result of every command and which `S#` it covered.

## Install locations

Skills are a folder with a `SKILL.md`. The folder name must equal the `name` field.

| Harness | Personal location | Project location |
|---|---|---|
| Claude Code | `~/.claude/skills/feature-ledger/` | `.claude/skills/feature-ledger/` |
| Codex CLI | `~/.codex/skills/feature-ledger/` | `.agents/skills/feature-ledger/` |
| Open convention (`npx skills`, many others) | `~/.agents/skills/feature-ledger/` | `.agents/skills/feature-ledger/` |

Locations change between versions of each tool. When in doubt, check the tool's own documentation,
or use the fallback below.

## Fallback for harnesses without a skills loader

Add this to the instruction file your tool reads (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, a rules
file, a system prompt):

```markdown
## Feature ledger

For substantial work (multi-session, must match a reference, changes a consumed contract, rewrite,
parity, handoff), read `<path-to>/feature-ledger/SKILL.md` and follow it. Create the ledger with
`node <path-to>/feature-ledger/scripts/new-ledger.mjs <feature-name>`.
```

If the tool cannot read files outside the project, vendor the folder into the repository
(`.agents/skills/feature-ledger/`) and point at that path.

## Without Node

`scripts/` is optional tooling. Without Node, copy `assets/ledger-template.md` by hand and check the
rules in `ledger-format.md` yourself. The protocol does not depend on the scripts.

## Language

Write the ledger in the language the project and the user already use for documents. Quote user
strings in the language they were written. Code, commit messages and identifiers follow the project's
existing convention (English by default).
