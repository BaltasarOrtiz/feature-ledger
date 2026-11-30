# Ledger format

The ledger is a single markdown file, one per feature, at `odd/tasks/<feature-name>.md` by default.
`<feature-name>` is kebab-case and stable for the life of the feature. Never overwrite another
feature's ledger.

The order is fixed: stable content first, growing content last. A reader (human or agent) reads
down to `## Log` to get the specification and then reads the Log for history.

## Skeleton

```markdown
# <Feature title>

Objective: <one or two sentences>
Branch: <branch>. Delivery: <strategy, e.g. one commit per work unit, local only>.
Test runner: <exact command>

## Specs

S1. Scope, quoted verbatim from the request:

    "<exact words>"

S2. <requirement, with evidence `path:line`>

## Tasks

T1. <title>. S1, S2. Route: inline. Status: pending.
    Files: `src/a.rs`, `tests/a.rs`.

## Log

L1 (user request, verbatim): <the original request, unedited>

L2 (baseline): <commands and observed results>
```

## Header

Three to five lines. Required keys, each on its own line starting at column 0:
`Objective:`, `Branch:`, `Delivery:`, `Test runner:`. `Branch:` and `Delivery:` may share a line.

## Specs

Numbered `S1.`, `S2.`, ... at the start of a line, sequential, no gaps, no duplicates. A spec may
continue on indented lines. Rules:

- **Quote exact strings.** Error messages, flag names, JSON field names, enum values, examples and
  the user's own words are copied verbatim and never summarized. Do not clean them up.
- **Cite evidence** with `path:line` for every statement about a reference.
- **Do not add requirements nobody asked for.** Mark assumptions as assumptions.
- Include these specs, in whatever numbers they land on: scope (S1), out of scope, architecture and
  build rules, tests (RED-first), the **deviation register**, and closure.

### Deviation register

One spec holds a numbered list of every deliberate difference from the reference. Each item states
what differs and why, and is appended in the same change that introduces the difference.

```
S10. Deliberate divergences, filled with evidence as each unit lands (never silently):
     1. <what differs> - <why>.
     2. ...
```

## Tasks

Each task starts at column 0 with `T1.`, `T2.`, ... sequential. One task is one independent unit of
behavior with its code, tests and docs together. A task entry carries:

| Field | Value |
|---|---|
| title | short noun phrase after `T#.` |
| linked specs | `S1, S3` or a range `S3-S5` |
| `Route:` | `inline` (you write it) or `delegated` (a bounded worker writes it) |
| `Status:` | `pending`, `in progress`, `done`, `blocked` or `dropped` |
| commit | for `done`, the short hash in backticks, e.g. `done (\`a1b2c3d\`)` |
| `Files:` | the paths the task may touch |

A task never lists a spec that does not exist. Every spec that states behavior should be covered by
at least one task.

## Log

Append-only, in order, `L1`, `L2`, ... at the start of a line.

- **L1** is the user's original request, verbatim, labeled `(user request, verbatim)`.
- **L2** is the verified baseline: commands run and the observed counts.
- Later entries record exploration facts, each delivered task (commit hash, observed RED and GREEN),
  user corrections (verbatim, dated), decisions and the closing review.
- End the final entry with `Risk: <items>` or `Risk: none`.

Never edit a past entry to change what happened. Append a correction instead.

## What the linter enforces

`node scripts/ledger-check.mjs <file> [--strict] [--json]`

Errors (exit 1): missing title; sections not in the order `Specs`, `Tasks`, `Log`; duplicate or
non-sequential `S#`, `T#`, `L#`; a task without a `Status:`; a task referencing a spec that does not
exist; a `done` task without a commit hash; no `L1`.

Warnings (exit 0, or 1 with `--strict`): missing header keys; a task without `Route:` or without any
spec link; a spec no task covers; `L1` not labeled verbatim.
