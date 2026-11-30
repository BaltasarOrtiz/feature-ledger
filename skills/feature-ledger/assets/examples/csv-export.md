# CSV export for the report command

Objective: add `report --format csv` that writes the same rows as the table output, RFC 4180 quoted,
without changing the existing table or json output.
Branch: `feat/report-csv`. Delivery: one commit per work unit, local only; no push or PR without explicit user word.
Test runner: `npm test`

## Specs

S1. Scope, quoted verbatim from the request:

    "Agregá un export a CSV al comando report. Que no cambie nada de lo que ya imprime."

    User answer to the single scope question ("headers always, or only with --headers?"):
    "Siempre con encabezado."

S2. Output contract, evidence `src/report/format.ts:41-88` (table) and `src/report/format.ts:90-122` (json):
    - `--format csv` prints one header line `id,name,status,updated_at` then one line per row, `\n` separated.
    - A field containing `,`, `"` or a newline is wrapped in `"` and each `"` is doubled (RFC 4180).
    - Exit code `0` on success. An unknown format keeps the existing message
      `Unknown format: <value>` and exit code `2` (`src/report/cli.ts:57`).

S3. Out of scope: `--format xlsx`, streaming output, locale-aware number formatting, the `export` command.

S4. Architecture and build rules: formatter lives in `src/report/csv.ts`, called from the existing
    format switch; no new dependency; `tsc --noEmit` and `eslint` stay clean; table and json output
    stay byte-identical.

S5. Tests (RED-first): unit tests for quoting (comma, quote, newline, empty field); a CLI test per
    format asserting stdout, stderr and exit code; one test pinning that `table` and `json` output is
    unchanged; probe: run the built binary against a fixture of 3 rows.

S6. Deliberate divergences, filled with evidence as each unit lands (never silently):
     1. `updated_at` is emitted as ISO 8601 UTC, not the table's local format - a spreadsheet sorts it correctly.
     2. Rows containing a lone `\r` are quoted too, though RFC 4180 only names CRLF - safer for Excel.

S7. Closure: full verification, probe, independent read-only review of the complete diff, one bounded
    correction batch, scoped recheck. High-risk items expected to fire: item 3 (a new value for a CLI option consumed by scripts).

## Tasks

T1. CSV field quoting. S2, S3, S4, S5. Route: inline. Status: done (`3f9a2c1`).
    Files: `src/report/csv.ts`, `src/report/csv.test.ts`.

T2. Wire `--format csv` into the report command. S1, S2, S4, S5. Route: inline. Status: done (`b71d0e4`).
    Files: `src/report/cli.ts`, `src/report/format.ts`, `src/report/cli.test.ts`, `README.md`.

T3. Closure: verification, probe, review, ledger record. S5, S6, S7. Route: inline. Status: done (`e08c5a7`).
    Files: `odd/tasks/csv-export.md`.

## Log

L1 (user request, verbatim): Agregá un export a CSV al comando report. Que no cambie nada de lo que ya imprime.

L2 (baseline, verified not trusted): `main` at `9d41b02`; `npx tsc --noEmit` exit 0; `npx eslint .` 0 warnings;
`npm test` exit 0 with 212 passed / 0 failed.

L3 (exploration, read-only): the format switch is `src/report/format.ts:12-30`; `table` and `json` share
`rowsToView` (`format.ts:33`), so any change there affects both. Unknown format is rejected in
`src/report/cli.ts:57`. To reconcile: the table uses local time, json uses ISO; CSV needs one choice.

L4 (T1 delivered, `3f9a2c1`): `csvField()` and `csvLine()`. RED: 5 tests failed on an empty module
(no quoting, no doubled quotes). GREEN: `csv.test.ts` 5 passed; eslint 0; tsc 0.

L5 (T2 delivered, `b71d0e4`): `--format csv` served through the existing switch; `rowsToView` untouched.
RED: CLI test failed with `Unknown format: csv`. GREEN: full suite 219 passed / 0 failed. Differential
check: old and new build produce identical stdout, stderr and exit code for `--format table` and
`--format json` over the 3-row fixture. README and `--help` text list the new format.

L6 (closure, `e08c5a7`): verification 219 passed, tsc 0, eslint 0. Probe: built binary against the
fixture, output opened in a spreadsheet import preview, 3 rows and the quoted comma field correct.
Independent read-only review found one blocker: a field with a lone `\r` was not quoted. Fixed in
`b2c4d90`, pinned by a regression test; recheck of that blocker passed. Deviation S6.2 recorded.
Risk: item 3 (a new value for a CLI option scripts may consume; existing values unchanged and pinned by test).
