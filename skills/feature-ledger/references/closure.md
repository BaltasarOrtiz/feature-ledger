# Closure

A feature is done when it is verified, probed against the real consumer, independently reviewed,
corrected once, and recorded. Closure is bounded on purpose: it ends, it does not loop.

## 1. Full verification

Run the project's full checks at the head of the branch: format check, lint (warnings as errors if
the project does that), the whole test suite, and the build of every artifact a consumer will run.
Compare the pass count with the baseline from Log L2. Record command and observed result.

Build before manual testing: a test run does not always rebuild the binary a client launches.

## 2. Probe against the real consumer

Unit and integration tests prove what you thought of. A probe proves what the consumer does.

- Drive the real client, protocol, CLI or UI against your implementation, using a fixture for any
  external dependency you cannot run (a fake child process, a local bare git remote).
- Script it so it can be re-run. Keep it outside the shipped code unless the project wants it.
- Record the frames, outputs or screenshots that matter and what you observed.

If no real consumer is reachable, say so in the ledger and name what was verified instead.

## 3. Independent review

An independent reviewer, who did not write the code, reads the **complete diff** of the feature
read-only. A fresh subagent, a second session or another agent all qualify; the author reviewing
their own diff does not.

Give the reviewer: the whole ledger down to `## Log`, the baseline commit, the diff range, and the
probe commands. Ask for severity-ranked findings.

Severity:

- **Blocker:** a defect caused by this change, or an unmet spec item, that reproduces with realistic
  input and did not reproduce at the baseline. Also always a blocker: silently ignoring an explicit
  option while reporting success, and changing existing output nobody asked to change.
- **Advisory:** defects already present at the baseline, out-of-domain inputs, style.

The reviewer runs probes in a scratch copy under the system temp directory, never in the worktree,
and leaves no file behind. Probes derive from the specs plus two invariants: data is unchanged after
a rejected command, and prior commands' output is identical to the baseline.

If the project has tooling for risk assessment or structured review, use it in addition. It never
replaces this step.

## 4. One correction batch

Fix **every** reported blocker in one batch. Commit each as a `fix:` naming the finding. Turn each
reproduced probe into a regression test.

## 5. Scoped recheck

Re-run only the checks that cover the reported blockers. A second correction happens only if the same
blocker still fails. A new finding at this stage is recorded as an advisory or a follow-up, not a new
round. Blockers still open after the bound become one **Needs your decision** result for the user,
with the open items and the missing proof. Do not add more verification.

## 6. Record

- Append the closing Log entry: verification results, probe outcome, review findings and how each
  was resolved or why it was deferred, final commit hashes.
- Fill the deviation register. Move durable facts that the next contributor needs into the
  project's own docs, with `edit`, not a rewrite.
- Close with the **Risk line**: `Risk: item N (reason)` per high-risk item touched, or `Risk: none`.
  Before writing `none`, check whether the diff changed shared code that behavior the request never
  mentioned also uses; if so, that is item 3.
- Commit: `docs: record <feature>, its probe and the review`.

## Scratch hygiene

Keep temporary directories, caches and `HOME` overrides outside the worktree. Whoever creates
scratch removes it, including the paths a worker or reviewer reports. A tool cache or scratch path
must not remain in the change.
