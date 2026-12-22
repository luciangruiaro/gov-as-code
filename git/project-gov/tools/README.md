# Tools

Whatever can be computed is computed here, so that people and agents spend their judgement only
where it is needed. A tool uses Python 3.12's standard library and nothing else, reads
`workspace.toml` through `workspace/config.py`, and gives the same output for the same input.
There is one folder per job.

```text
tools/
├── workspace/      the workspace itself
│   ├── config.py       loads workspace.toml, resolves every path, reads .env (all tools import it)
│   ├── index.py        writes the shared drive's INDEX.md and the tree in WORKSPACE.md
│   └── new_project.py  starts a new project's workspace (skeleton only; never copied)
├── architecture/   the decisions
│   └── adr_index.py    rebuilds the ADR index in architecture/decisions/README.md
├── mirrors/        one-way mirrors onto the shared drive                    (stubs)
│   ├── backlog.py      the backlog handler (Jira, Azure DevOps…) → Backlog/
│   └── feedback.py     the app's feedback table → Feedback/
├── repos/          the product repositories beside this one
│   ├── sync.py         clones them, then fast-forwards only                 (stub)
│   └── scan.py         refreshes their code graphs: Graphify and GitNexus
└── reporting/      what people read
    ├── digest.py       the workspace update's evidence bundle, since the last update sent
    ├── chat.py         posts one message to a team chat space (the only tool that sends anything)
    └── dashboard.py    one offline HTML dashboard                            (stub)
```

The PRD's own tools live with it, in [`../prd/sync/`](../prd/sync/SYNC.md): `sync.py` turns Word
into the Markdown mirror, and `impact.py` turns a change in the mirror into the decisions it
touches.

## Run them

| Tool | State | Run |
|---|---|---|
| `workspace/index.py` | implemented | `py -3.12 tools/workspace/index.py [--check]` |
| `workspace/new_project.py` | implemented, skeleton only | `py -3.12 tools/workspace/new_project.py --name NAME --slug SLUG --dest PATH [--shared PATH] [--keep-samples] [--dry-run]` |
| `architecture/adr_index.py` | implemented | `py -3.12 tools/architecture/adr_index.py [--check]` |
| `mirrors/backlog.py` | **stub** | `py -3.12 tools/mirrors/backlog.py [--full] [--dry-run]` |
| `mirrors/feedback.py` | **stub** | `py -3.12 tools/mirrors/feedback.py [--full] [--dry-run]` |
| `repos/sync.py` | **stub** | `py -3.12 tools/repos/sync.py [--check] [--clone]` |
| `repos/scan.py` | implemented | `py -3.12 tools/repos/scan.py [--check] [--only graphify\|gitnexus] [PATH ...]` |
| `reporting/digest.py` | implemented | `py -3.12 tools/reporting/digest.py [--since-last] [--hours N] [--until "YYYY-MM-DD HH:MM"] [--fetch]` |
| `reporting/chat.py` | implemented | `py -3.12 tools/reporting/chat.py [--to SPACE] [--persona NAME] [--thread KEY] [--dry-run] ("message" \| --file PATH)` |
| `reporting/dashboard.py` | **stub** | `py -3.12 tools/reporting/dashboard.py [--out FILE]` |

## Implement a stub

A stub already has its command line, and its docstring holds the full contract: inputs, outputs,
file formats and rules. Run it, and it exits with code 2 and points to that contract.

Plan it first (`dev-plan`), then write the tests, then the code. Keep to the contract, or change
the docstring and this page in the same commit.

## Conventions

- A new tool goes in the folder of the job it serves. Create a folder only for a new job.
- A tool puts `tools/` on `sys.path` and imports `from workspace import config`. Tools never
  import each other across folders: what they share belongs in `workspace/`.
- `--check` changes nothing, and exits with code 1 when an output is stale. `--dry-run` prints
  the plan and writes nothing.
- A tool writes only after every fetch has succeeded, and only the files whose content changed.
