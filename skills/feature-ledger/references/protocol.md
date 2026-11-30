# Protocol

Each phase has an entry condition, the work, and an exit condition. Do not start a phase before the
previous exit condition holds.

## Phase 0: Authorize

**Entry:** a user request.
**Work:** decide whether it explicitly asks for a change. Investigation, explanation, review, audit,
comparison and "propose a solution" are read-only. Ambiguous or conditional intent: ask one question
and stay read-only.
**Exit:** explicit change intent, or a read-only answer delivered.

## Phase 1: Explore

**Entry:** authorized change.
**Work:** map the reference and the code you will change, proportionate to the request.
- Locate the oracle: upstream source, spec, legacy behavior, existing sibling feature.
- Record facts as `path:line`. Record contradictions as "to reconcile", not as decisions.
- Take a baseline: format, lint and the full test suite, with the observed pass count. A claim of
  "I broke nothing" needs this number.
- Map every place that shares the code you will change (parsers, helpers, string gates, options).
**Exit:** you can state what changes, where, and what the reference says, with evidence.

## Phase 2: Ask once

Ask a scope question only when a real product or scope decision is open. One question, with a
recommended option first. Stop and wait. Quote the answer verbatim into S1 of the ledger.

## Phase 3: Open the ledger

1. `node scripts/new-ledger.mjs <feature-name>` (or copy `assets/ledger-template.md`).
2. Fill the header: objective, branch, delivery strategy, test runner.
3. Write Specs:
   - S1 is the scope, quoted verbatim, with the user's answer to the scope question.
   - One spec per requirement, each with evidence and the exact strings it must produce.
   - A spec for **out of scope** (name the neighbors you will not touch).
   - A spec for **architecture and build rules** (boundaries, dependency policy, lint limits).
   - A spec for **tests** (what is asserted at which level, RED-first).
   - A **deviation register** spec, empty at first, filled as units land.
   - A **closure** spec naming the review and the risk items expected to fire.
4. Write Tasks: one per independent unit of behavior, each linked to its specs, with a route.
5. Write Log: L1 is the request verbatim. L2 is the verified baseline. L3 is the exploration facts.
6. `node scripts/ledger-check.mjs <file>` must pass.
7. Commit: `docs: open the <feature> feature ledger`.

**Exit:** ledger committed and lint-clean.

## Phase 4: Deliver tasks

Run tasks in order, one at a time, unless two are truly independent (disjoint files, no shared
state), in which case they may run in parallel with one owner each.

For each task:
1. Re-read the ledger from the top to `## Log`. Do not work from memory.
2. **RED.** Write the smallest tests that assert every observable effect of the rule (output,
   exit code, persisted data) through the public interface. Run them. Confirm they fail for the
   right reason. For existing behavior you touch, add one test pinning the old behavior.
3. **GREEN.** Implement. Reuse the existing helper for shared state; never re-implement a step in a
   new shape. Run focused tests, then format and lint.
4. **Differential check** when shared code changed: run the old build and the new build on the
   same inputs and compare stdout, stderr and exit code. Any unrequested difference is a regression.
   Do this in a scratch copy outside the worktree; do not commit it.
5. **Commit** the unit (code, tests, docs together). See `commits.md`.
6. **Update the ledger:** task status `done (<hash>)`, a Log entry with the observed RED and GREEN
   evidence, and any divergence appended to the deviation register. Commit the ledger edit with
   the unit or in the next `docs:` commit.

A requirement change appends the user's words verbatim to the Log, rewrites only the affected `S#`,
and reopens only the linked task.

**Exit:** every task `done` with a hash, or explicitly stopped by the user.

## Phase 5: Close

See `closure.md`. Full verification, a probe against the real consumer, an independent read-only
review of the complete diff, **one** correction batch, a recheck limited to the reported blockers,
then a closing `docs:` commit that records the outcome.

## Phase 6: Report

Give the observed result of every check, every failed or skipped check, the commit per task, the
Risk line and the next step. If something is left pending, say what and why.

## Resuming an interrupted feature

1. Read the ledger file. Read `## Tasks` and the last Log entries.
2. If a memory store or mirror exists, read it too and reconcile. Preserve both when they conflict
   and ask only about the real conflict.
3. Run `git log --oneline` and compare the task hashes with reality.
4. Re-run the baseline checks. Resume at the first task not `done`.

## Handing off to another agent

Hand off by reference, never by paraphrase. Name the file and the task, for example
`Spec: odd/tasks/<feature>.md, T2, S3-S4`. Tell the worker to read the ledger down to `## Log`
before editing, to stay inside the files the task lists, and to report which `S#` it covered and
the observed result of each command it ran.
