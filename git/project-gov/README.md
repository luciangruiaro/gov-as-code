<div align="center">

# project-gov

**Project Name's governance as code: what we agreed, why, and the rules that follow from it.**

[The map](WORKSPACE.md) ·
[The rules](AGENTS.md) ·
[Decisions](architecture/decisions/README.md) ·
[Open questions](architecture/questions.md) ·
[Sync the PRD](prd/sync/SYNC.md) ·
[Set up](#set-up-once-per-machine)

</div>

<!-- SKELETON:BEGIN (a new project never gets this note) -->
> [!NOTE]
> This is the template. In a project, this repository is called `<slug>-gov`, and it says the
> project's own name wherever this copy says "Project Name".
> [The quick start](../../README.md#quick-start) makes one.
<!-- SKELETON:END -->

We version the code that defines our software. The requirements, the decisions and the
workflows that shape it usually live outside version control, where nobody can say when they
changed or what the change touched. This repository versions them too. People and coding agents
read the same files, follow the same rules, and see every change as a diff.

New here? Read the [map](WORKSPACE.md) to see where everything is, then the
[rules](AGENTS.md), which bind people and agents alike.

## The loop

```mermaid
flowchart LR
    prd["<b>PRD</b><br/>in Word, where<br/>the client works"] -->|"sync"| diff["<b>Diff</b><br/>what changed,<br/>by requirement"]
    diff -->|"impact"| sheet["<b>Worksheet</b><br/>the decisions<br/>it touches"]
    sheet -->|"a person<br/>answers"| adr["<b>Decisions</b><br/>ADRs, the law"]
    adr -->|"bind"| code["<b>Code</b><br/>product<br/>repositories"]
    code -->|"digest, reviews,<br/>feedback"| prd
    %% GitHub's zoom buttons cover the bottom-right corner: a blank box keeps it free
    code ~~~ room["#nbsp;"]
    style room fill:none,stroke:none

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    classDef aside fill:#ffffff,stroke:#1cb9c8,stroke-width:2px,color:#2c2d2f
    class adr stage
    class prd,code open
    class diff,sheet aside
```

A changed requirement finds every decision that cites it. A person decides what the change
means, and the decision binds the code. Where the code departs from a decision, the
[deviation register](architecture/deviations/README.md) says so, with the condition that ends
the exception.

## The instruments

| Instrument | Where | Its rule |
|---|---|---|
| Requirements | [`prd/`](prd/README.md), mirrored from Word on the shared drive | Edit Word, then sync. Never edit the mirror |
| Impact of a change | `prd/sync/impact.py` → `resources/audits/*_prd-adr-alignment.md` | Every changed requirement id finds the decisions that cite it |
| Decisions | [`architecture/decisions/`](architecture/decisions/README.md) | Only ratified ADRs bind. Supersede one, never weaken it |
| Deviations | [`architecture/deviations/`](architecture/deviations/README.md) | Code that departs from a ratified ADR has a row, with an exit condition |
| Questions | [`architecture/questions.md`](architecture/questions.md) | What isn't confirmed carries a `q…` or an `a…` id |
| The map | [`WORKSPACE.md`](WORKSPACE.md), and `shared/INDEX.md` on the drive | Current state only |
| Skills | [`resources/skills/`](resources/skills/README.md) | None is committed: your agent installs the latest from the sources |
| The brand | [`resources/ui-kit/`](resources/ui-kit/README.md) | Every HTML page takes its look from two files. Replace them to rebrand |
| Working material | [`resources/`](resources/README.md): plans, brainstorms, investigations, audits | Dated and never deleted. A new version puts a banner on the old one |
| Code graphs | `graphify-out/` and `.gitnexus/` in each repository | Optional. Agents ask the graph before they read the code |

## How a decision reaches the code

1. Each product repository's agent file has a `## Governance` block, which points here and
   lists the ADRs it keeps.
2. A merge request cites its ticket and the ADRs it touches. The `dev-architecture` skill
   checks its diff against the ratified ones.
3. Each repository runs the checks that its ADRs name as acceptance criteria. No pipeline comes
   with the workspace: once a repository has one that runs them, they hold on every change.
4. The daily digest reports what moved, in the code and in the decisions, before the team
   meets.

A person makes every merge and ratifies every decision.

## Set up, once per machine

You need Git, Python 3.12 or newer, and pandoc 3 or newer for the PRD sync.

1. Clone this repository into a `git/` folder inside a folder for the workspace. Then link the
   shared drive in beside `git/`: [section 5 of the map](WORKSPACE.md#5-the-shared-drive) has the
   command for your system.
2. Copy `.env.example` to `.env`, and fill in what you use. It stays on your machine.
3. Run the checks:

   ```text
   py -3.12 -m unittest discover -s tests
   py -3.12 prd/sync/sync.py --check
   ```

   The first ends with `OK`. Once the master PRD is in `PRD/` on the drive, the second says whether
   its mirror is current.

4. Ask your coding agent to scaffold the skills:
   [`resources/skills/README.md`](resources/skills/README.md) says how. The tools work without them.

These pages say `py -3.12`. On macOS and Linux, type `python3` instead, and on Windows with only a
newer Python, `py -3`.

## What works today

| Part | State |
|---|---|
| PRD sync and impact, the ADR index, the workspace index, the code-graph scan, the digest's collector, the chat sender | Implemented and tested |
| Backlog mirror, feedback mirror, code sync, dashboard | Stubs, each with its full contract: a project implements them for its own systems ([`tools/README.md`](tools/README.md)) |
| Pipelines | None: people and their agents run the checks, until a repository adds a pipeline of its own |
