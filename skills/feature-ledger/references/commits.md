# Commits

One work unit is one commit. A work unit is the smallest coherent behavior with its tests and its
docs. Commits are the audit trail; the ledger records which commit holds which task.

## Format

Conventional Commits: `type(scope): subject`.

- **Subject is imperative and describes behavior**, not files: `serve PR status for a workspace`,
  not `update git.rs`.
- Lowercase after the colon, no trailing period, about 72 characters or fewer.
- Types in use: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `perf`.
- Follow the project's own attribution policy for co-author lines. Default: none.
- A body is optional. Add one for a contract change: one or two lines of why, never a diff recap.

## Layering

Commit from the inside out so each commit builds and passes on its own:

```
docs:       open the <feature> feature ledger
feat(proto):   model the messages and their shapes          <- contract first
feat(core):    the adapter / domain logic                    <- behavior
feat(server):  serve it over the real interface             <- exposure
test:          end-to-end through the real interface         <- proof
fix:           what the independent review found             <- review findings
docs:          record the feature, its probe and the review   <- closure
```

Not every feature needs every layer. The order is the rule: types and contracts before behavior,
behavior before exposure, proof before closure.

## Rules

1. **Tests and docs ride with the behavior.** Never a "tests later" commit for the same unit. A
   dedicated `test:` commit is for end-to-end proof that spans units.
2. **Each commit stands.** Format, lint and the affected tests pass at every commit.
3. **A `fix:` is a review finding or a regression**, named in its subject, not a vague "address
   feedback".
4. **High-risk units get their own commit** so an independent review can take them alone.
5. **Slice size.** Aim for about 400 authored changed lines (additions plus deletions, generated
   files excluded) per unit. This is a planning heuristic, not a gate: never split artificially,
   delete comments, or omit tests to fit. If the correct solution is bigger, explain why and go on.
6. **Branch first.** If you are on the default branch, create a feature branch before the first
   commit.
7. **Do not stage unrelated changes.** Check `git status` and add by path.
8. **Local only.** Do not push, open a PR or merge without the user's explicit word.

## Recording

After each task commit, write the short hash into the task (`Status: done (\`a1b2c3d\`)`) and add
a Log entry. If the ledger edit lands in a later `docs:` commit, that is fine; the hash must still
be the commit that holds the behavior.

## Large features

When the forecast or the running count passes about 400 changed lines, choose a delivery strategy
before the next commit and record it in the ledger header: stacked slices to the default branch, a
chain on a feature branch, or a single PR with a stated reason. Record slice boundaries and which
commits each slice holds.
