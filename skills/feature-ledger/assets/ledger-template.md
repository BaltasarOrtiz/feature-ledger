# {{TITLE}}

Objective: <one or two sentences: what ships and for whom>
Branch: <branch>. Delivery: one commit per work unit, local only; no push, PR or merge without explicit user word.
Test runner: <exact command, e.g. `cargo test --workspace` or `npm test`>

## Specs

S1. Scope, quoted verbatim from the request:

    "<paste the exact words>"

    User answer to the scope question (if one was asked): "<exact answer>"

S2. <First requirement. State the rule, the exact strings it produces, and the evidence `path:line`.>

S3. Out of scope: <name the neighbors you will not touch, one per line or comma separated>.

S4. Architecture and build rules: <module boundaries, dependency policy, lint and size limits, what
    must stay byte-identical>.

S5. Tests (RED-first): <which behaviors are asserted at which level; what the end-to-end proof is;
    the probe against the real consumer>.

S6. Deliberate divergences, filled with evidence as each unit lands (never silently):
     1. <none yet>

S7. Closure: full verification, probe, independent read-only review of the complete diff, one bounded
    correction batch, scoped recheck. High-risk items expected to fire: <list or "none">.

## Tasks

T1. <Title of the first unit of behavior>. S1, S2, S3, S4, S5. Route: inline. Status: pending.
    Files: `<path>`, `<test path>`.

T2. Closure: full verification, probe, review, ledger record. S5, S6, S7. Route: inline. Status: pending.
    Files: `<ledger path>`.

## Log

L1 (user request, verbatim): <paste the original request unedited>

L2 (baseline, verified not trusted): <commit>; format <result>; lint <result>; tests <N passed / M failed>.

L3 (exploration, read-only): <facts with `path:line`; contradictions listed as "to reconcile">.
