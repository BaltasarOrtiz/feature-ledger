---
name: feature-ledger
description: >-
  Runs substantial software work from one living document, the feature ledger: Specs quoted verbatim
  with evidence, Tasks that carry their commit hash, and an append-only Log. Drives delivery task by
  task with observed RED before GREEN, one conventional commit per work unit, a deviation register,
  an independent read-only review and a single bounded correction batch. Use when work spans
  several sessions or agents, must match a reference (upstream code, a spec, a legacy system), changes
  a contract other code consumes, is a rewrite or parity port, or the user asks for a plan, a ledger,
  spec-driven or task-by-task delivery, or a handoff. Skip it for a one-file fix or a question.
license: MIT
metadata:
  version: "0.1.0"
  repository: https://github.com/BaltasarOrtiz/feature-ledger
---

# Feature Ledger

Run big work from a document, not from memory. The **ledger** is one markdown file per feature. It
holds what was asked (verbatim), what is true (with evidence), what is done (with commit hashes) and
what changed along the way (append-only). Any agent can resume the work from the ledger and
`git diff` alone, which is the test for whether it was needed.

This skill is harness-agnostic. It needs only a shell, a file editor and git. Subagents, task lists
and memory stores are optional accelerators: see `references/harness-adaptation.md`.

## When to use

Use the ledger when at least one holds:

- The work will not fit one session, or another agent may continue it.
- A reference defines correct (upstream source, RFC, legacy system, design) and you must match it.
- The change touches a contract others consume: wire format, CLI flags, config, persisted data.
- The user asked for a plan, a task breakdown, parity, a rewrite, or a handoff.

Do **not** use it for a single understood change you can finish and diff in one sitting. Edit, run
the tests, report. A ledger on a typo is ceremony.

## The loop

Run the phases in order. Details, entry and exit criteria: `references/protocol.md`.

| # | Phase | Output |
|---|---|---|
| 0 | **Authorize** | Explicit change intent. Investigation, review and proposals stay read-only. |
| 1 | **Explore** | Map the reference with `path:line` evidence. Write nothing yet. |
| 2 | **Ask once** | One scope question, then stop and wait. Skip if scope is already explicit. |
| 3 | **Open the ledger** | `odd/tasks/<feature>.md` from `assets/ledger-template.md`, plus a `docs:` commit. |
| 4 | **Deliver tasks** | Per task: RED observed, GREEN, checks, one commit, hash and Log entry in the ledger. |
| 5 | **Close** | Full verification, a probe against the real consumer, independent review, one correction batch, scoped recheck, a closing `docs:` commit. |
| 6 | **Report** | Observed results, every failed or skipped check, the Risk line, the next step. |

## The ledger format

Fixed order, stable content first, growing content last. Full grammar: `references/ledger-format.md`.

```
# <Feature title>
Objective / Branch / Delivery / Test runner         (header, 3-5 lines)

## Specs      S1..Sn  quoted requirements + evidence; out-of-scope; deviation register
## Tasks      T1..Tn  one entry each: linked S#, route, status, commit hash, files
## Log        L1..Ln  L1 = the user's request verbatim; later entries only append
```

Scaffold one with `node scripts/new-ledger.mjs <feature-name>`. Lint it with
`node scripts/ledger-check.mjs <file>`.

## Hard rules

1. **Read-only until intent is explicit.** Questions, audits and "how would you" stay read-only.
2. **Quote, never paraphrase.** User strings, error messages, flags and examples go into Specs
   verbatim, in the user's language. Number them; do not reword them.
3. **Cite evidence.** A claim about the reference carries `path:line`. Unverified means unmarked
   as fact: label it an assumption.
4. **RED before GREEN, observed.** Run the test and see it fail for the right reason, then fix.
   State the exception when no runner or no meaningful RED exists (docs, config).
5. **One work unit, one commit.** Behavior, its tests and its docs travel together. Conventional
   commit subject, imperative, describing behavior. Record the hash in the task.
6. **Check off only what you observed.** A failed, skipped or unavailable check is written down,
   never rounded up to done.
7. **Divergence is recorded the moment it happens.** Every place you differ from the reference goes
   into the deviation register with the reason. Nothing diverges silently.
8. **A capability claim is a promise.** Never advertise a flag, feature or mode before it works.
9. **Do not break what already works.** When you change shared code, pin the previous behavior of
   each caller with a test, and compare old against new on that input.
10. **No push, PR, merge or deploy without explicit word.** Local commits on a feature branch are
    part of the work; publishing is the user's call.
11. **One question at a time**, then stop.
12. **Close with a Risk line** naming the high-risk items touched, or `Risk: none`.

## High-risk items

A change is high risk when a mistake is hard to detect, hard to undo, or reaches beyond the change:
(1) data or irreversible effects, (2) security and permissions, (3) contracts others consume,
(4) concurrency, (5) delivery or environment (installers, CI, dependencies, new subprocesses),
(6) nothing would catch a regression. Any hit earns the independent review in phase 5.

## Reporting

End every delivery with: what was verified (command and observed result), what failed or was
skipped, the commit per task, the Risk line, and the single next step. Hedged wording ("should
work") is not a result.

## Files in this skill

- `references/protocol.md`: each phase, entry and exit criteria, resume procedure.
- `references/ledger-format.md`: exact ledger grammar, what the linter enforces.
- `references/commits.md`: commit layering, subjects, slice size, work-unit rules.
- `references/closure.md`: verification, probe, review, correction bound, deviation register.
- `references/harness-adaptation.md`: subagents, task lists, memory and no-tools fallbacks.
- `assets/ledger-template.md`: the template. `assets/examples/csv-export.md`: a complete worked ledger.
- `scripts/new-ledger.mjs`, `scripts/ledger-check.mjs`: scaffold and lint (Node 18+, no dependencies).
