# AGENTS.md: rules for the skeleton

This repository is the **governance-as-code skeleton**: every new project's workspace starts as
a copy of it. It holds both layers of that workspace: `shared/`, the template of the synced
drive, and `git/project-gov/`, the template of the governance repository.

People and every coding agent follow the same rules here, and this file is where they are
written. `CLAUDE.md` imports it, and other agents read it directly.

Inside `git/project-gov/`, [that folder's own rules](git/project-gov/AGENTS.md) apply too. Every
new project inherits them, so a rule for all projects goes there, and a rule for the skeleton
alone goes here.

## Rules

1. **No client content, ever.** No names, data or documents from a real client. Every example is
   fictional and marked `SAMPLE`, and the bootstrap leaves it out of a new project.
2. **Keep the two layers in step.** A folder added to `shared/` gets a README, and a row in
   `git/project-gov/WORKSPACE.md`. A tool added to `git/project-gov/tools/` gets a test, and a
   row in that folder's README. [`CONTRIBUTING.md`](CONTRIBUTING.md) says what goes with every
   other part.
3. **Run the tests before you hand over.** From `git/project-gov`, run
   `py -3.12 -m unittest discover -s tests`. It must pass.
4. **Commit only when asked, and never push unless asked.** Group commits with the
   `dev-group-and-commit` skill, if it is installed.

## Where to look

| To find | Read |
|---|---|
| What this is, and how to start a project from it | [`README.md`](README.md) |
| What lives where in a workspace | [`WORKSPACE.md`](git/project-gov/WORKSPACE.md) |
| How to change a part, and how to check it | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Why it works this way | [`PHILOSOPHY.md`](PHILOSOPHY.md) |
| What the code does | The code graphs, below |

## Code intelligence

Two snapshots of the code here answer most questions without a scan of the whole repository.
They cover code only: for the documents, start from the table above.

| Graph | Where | Ask it |
|---|---|---|
| **Graphify** | `graphify-out/`, at the root | The shape of the code: read `GRAPH_REPORT.md`, then run `graphify query "<question>"` |
| **GitNexus** | `.gitnexus/`, at the root, indexed as `gov-as-code` | One symbol: its callers, its flows, and what a change to it would break |

[The template's rules for them](git/project-gov/AGENTS.md#code-intelligence) hold here too. In
short:

1. **Keep them fresh.** From the root, `py -3.12 git/project-gov/tools/repos/scan.py --check .`
   says whether they are, and the same command without `--check` refreshes them. If you cannot
   refresh, say that your answer comes from the last scan.
2. **Before you change a function, a class or a method,** run GitNexus `impact` on it
   (upstream), and report what depends on it. Warn the user before you go ahead on a HIGH or
   CRITICAL risk. Before you commit code, run `detect_changes`.
3. **The code is the witness.** Without a graph, read the code, and say that a scan would make
   the next session faster.
4. **No tool writes into this file or `CLAUDE.md`.** Never run `graphify claude install` or
   `graphify codex install`. The full `/graphify` skill costs tokens: run it when the user asks.
