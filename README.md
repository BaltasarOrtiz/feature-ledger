<p align="center">
  <img src="docs/assets/feature-ledger.gif" width="760"
       alt="Minimal white-on-black animation. The title feature-ledger types out, seven phases light up from authorize to report with a one-line description each, and a ledger fills with specs, tasks that gain commit hashes, and an append-only log." />
</p>

<p align="center">
  <a href="docs/how-it-works.md">How the agent works</a> &nbsp;·&nbsp;
  <a href="skills/feature-ledger/SKILL.md">SKILL.md</a> &nbsp;·&nbsp;
  <a href="skills/feature-ledger/assets/examples/csv-export.md">Worked example</a> &nbsp;·&nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

# feature-ledger

**An Agent Skill for running big software work from one living document.** The *feature ledger* holds
what was asked (verbatim), what is true (with `path:line` evidence), what is done (with commit hashes)
and what changed on the way (append-only). Work moves task by task: RED observed before GREEN, one
conventional commit per work unit, every deviation from the reference registered, then an independent
read-only review and a single bounded correction batch.

It is plain markdown plus two small Node scripts. It works in any coding agent that can read files,
run shell commands and use git.

```
## Specs   S1..Sn   quoted requirements, evidence, out-of-scope, deviation register
## Tasks   T1..Tn   linked specs, route, status, commit hash, files
## Log     L1..Ln   L1 = the request verbatim; everything after only appends
```

## Why

Long agent work fails in predictable ways: the request gets paraphrased until it drifts, "done" means
"I think so", a second agent cannot tell what was decided, and nobody knows which commit holds what.
The ledger fixes the cause, not the symptom. Resuming means reading one file and `git log`.

## Install

The skill is the folder [`skills/feature-ledger`](skills/feature-ledger). Install it with whichever
route your agent supports. The repository is private, so every route needs git access to it
(`gh auth login`, an SSH key, or a credential helper).

### `npx skills` (works across many agents)

```bash
npx skills add https://github.com/BaltasarOrtiz/feature-ledger --skill feature-ledger
```

### Claude Code plugin

Inside Claude Code:

```
/plugin marketplace add BaltasarOrtiz/feature-ledger
/plugin install feature-ledger@feature-ledger
```

### Codex plugin

```bash
codex plugin marketplace add BaltasarOrtiz/feature-ledger
codex plugin add feature-ledger@feature-ledger
```

### Clone and link (any agent, updates with `git pull`)

```bash
gh repo clone BaltasarOrtiz/feature-ledger
cd feature-ledger
./install.sh --claude        # ~/.claude/skills
./install.sh --codex         # ~/.codex/skills
./install.sh --agents        # ~/.agents/skills (open convention)
./install.sh --all           # all three
./install.sh --target DIR    # any directory your agent reads skills from
./install.sh --list | --uninstall | --copy
```

On Windows PowerShell:

```powershell
.\install.ps1 -Target claude   # claude | codex | agents | all | <path>
.\install.ps1 -Copy            # copy instead of junction
.\install.ps1 -Uninstall
```

### Manual

Copy `skills/feature-ledger/` into your agent's skills directory. The folder name must equal the
`name` in `SKILL.md`. Locations per harness are in
[`references/harness-adaptation.md`](skills/feature-ledger/references/harness-adaptation.md).

### Agents without a skills loader

Add this to `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or your rules file:

```markdown
For substantial work (multi-session, must match a reference, changes a consumed contract, rewrite,
parity, handoff), read `<path>/feature-ledger/SKILL.md` and follow it.
```

## Use

Ask in plain words. The skill's description tells the agent when to load it.

> "Port the export command to the new engine and match the upstream output exactly. Use a ledger."
>
> "Resume the `csv-export` ledger and continue with the next task."
>
> "Review this feature against its ledger."

Or drive the tooling yourself (Node 18+, no dependencies):

```bash
node skills/feature-ledger/scripts/new-ledger.mjs csv-export        # creates odd/tasks/csv-export.md
node skills/feature-ledger/scripts/ledger-check.mjs odd/tasks/csv-export.md [--strict] [--json]
```

## How the agent works

```mermaid
flowchart LR
    U(["Request"]) --> X["Explore: reference, baseline"]
    X --> L["Open the ledger: Specs, Tasks, Log"]
    L --> T["Per task: RED, GREEN, checks, commit, update ledger"]
    T -->|more tasks| T
    T -->|all done| V["Close: verify, probe, independent review"]
    V --> F["One fix batch, scoped recheck"]
    F --> R(["Report with Risk line"])
```

The full set of diagrams (the loop, the sequence between agent, ledger, git and reviewer, a task's
state machine, and what is written where) is in [`docs/how-it-works.md`](docs/how-it-works.md).

## The loop

| # | Phase | Output |
|---|---|---|
| 0 | Authorize | explicit change intent; everything else stays read-only |
| 1 | Explore | reference mapped with `path:line`, baseline measured |
| 2 | Ask once | one scope question, answer quoted into S1 |
| 3 | Open the ledger | `odd/tasks/<feature>.md`, lint-clean, `docs:` commit |
| 4 | Deliver tasks | RED, GREEN, checks, one commit, hash recorded, Log entry |
| 5 | Close | verification, probe, independent review, one correction batch, recheck, `docs:` commit |
| 6 | Report | observed results, failures, Risk line, next step |

Twelve hard rules and the high-risk list are in [`SKILL.md`](skills/feature-ledger/SKILL.md). A
complete worked ledger is in [`assets/examples/csv-export.md`](skills/feature-ledger/assets/examples/csv-export.md).

## Repository layout

```
skills/feature-ledger/
  SKILL.md                      entry point (frontmatter + the loop + hard rules)
  references/                   protocol, ledger format, commits, closure, harness adaptation
  assets/ledger-template.md     the template
  assets/examples/              a complete worked ledger
  scripts/                      new-ledger.mjs, ledger-check.mjs
docs/how-it-works.md            diagrams: the loop, sequence, task states, what is written where
docs/assets/feature-ledger.gif  the animated banner (minimal, monochrome; generated by tools/make-banner.py)
tools/make-banner.py            regenerates the banner (Python 3.9+, Pillow)
.claude-plugin/ .codex-plugin/ .agents/plugins/    plugin and marketplace manifests
install.sh  install.ps1         link or copy into agent skill directories
tests/                          frontmatter check and linter tests (node:test)
AGENTS.md  llms.txt             machine-readable entry points
```

## Compatibility

| Harness | How | Notes |
|---|---|---|
| Claude Code | plugin, `~/.claude/skills`, `.claude/skills` | subagents optional |
| Codex CLI | plugin, `~/.codex/skills`, `.agents/skills` | subagents optional |
| Any agent that follows the `SKILL.md` convention | `npx skills`, `~/.agents/skills` | |
| Anything else | pointer in the instruction file | needs shell and git only |

No harness-specific tool is required. See the capability map in
[`references/harness-adaptation.md`](skills/feature-ledger/references/harness-adaptation.md).

## Develop

```bash
node tests/frontmatter.mjs                 # SKILL.md frontmatter is valid
node --test                         # linter behavior
node skills/feature-ledger/scripts/ledger-check.mjs skills/feature-ledger/assets/examples/csv-export.md
```

CI runs the same checks. Version bumps go in `SKILL.md` (`metadata.version`), both plugin manifests
and [`CHANGELOG.md`](CHANGELOG.md) together.

## License

[MIT](LICENSE)
