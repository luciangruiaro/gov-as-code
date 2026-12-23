# The project's repositories

Every repository of the project is cloned into this folder, side by side. One of them,
`project-gov`, governs the others: it holds the requirements, the decisions, the rules and
the map of the whole workspace.

**Start with the map: [`project-gov/WORKSPACE.md`](project-gov/WORKSPACE.md).** It says what
lives where, who writes it and how it flows.

```mermaid
flowchart BT
    gov["<b>project-gov</b><br/>requirements, decisions, rules, skills, the map"]
    subgraph product["Product repositories"]
        direction LR
        be["<b>project-be</b><br/>backend"] ~~~ fe["<b>project-fe</b><br/>frontend"] ~~~ data["<b>project-data</b><br/>data"] ~~~ devops["<b>project-devops</b><br/>infrastructure"] ~~~ test["<b>project-test</b><br/>acceptance tests"]
    end
    gov <-->|"its decisions bind the code,<br/>and its agents and reviews read it"| product

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    classDef zone fill:transparent,stroke:#1cb9c8,stroke-width:1px,stroke-dasharray:4 3
    class gov stage
    class be,fe,data,devops,test open
    class product zone
```

Each folder is a Git repository of its own, with its own history, remote and pipeline. Which
ones a project has is set in [`project-gov/workspace.toml`](project-gov/workspace.toml): the
names above are the template's, and a project keeps the ones it needs.

## Why governance has its own repository

**Several repositories keep the same decision.** A rule about sign-in binds the API and the page.
Written once, in one place, it can't disagree with itself.

**Decisions have their own readers.** A product owner can follow this history without reading code,
and the people who answer for a decision are the ones who review it.

**The code says which rules it was built to.** The `## Governance` block of each product repository
names the commit of `project-gov` that it follows.

## Why side by side

**The code is the witness.** A ticket says what someone meant to do, and a document says what
someone believes was done. With every clone next to the governance repository, an agent, a
review or the daily digest opens the code itself and checks.

**One change can cross repositories.** A new field may touch the database, the API and the
screen. When they sit together, one person or one agent can plan, build and review that change
from end to end.

**The rules are one folder away.** Each product repository's agent file has a short
`## Governance` block that points to `../project-gov` and lists the decisions it keeps. The
path is the same on every machine.

To add a repository, follow
[section 4 of the map](project-gov/WORKSPACE.md#4-repositories).

## The sample: Hello World

Three small repositories are already here, to show the model on real code. Together they are the
first release of a fictional product: one page that shows a greeting read from a database.

| Repository | Its one job | Keeps |
|---|---|---|
| [`project-db`](project-db/README.md) | The schema: Postgres and plain SQL | [ADR-004](project-gov/architecture/decisions/ADR-004-sample-hello-world-three-repositories.md), [ADR-005](project-gov/architecture/decisions/ADR-005-sample-hello-world-postgres.md) |
| [`project-be`](project-be/README.md) | The API: one endpoint on Python's standard library | ADR-004, [ADR-006](project-gov/architecture/decisions/ADR-006-sample-hello-world-python-api.md) |
| [`project-fe`](project-fe/README.md) | The page: React on Vite, wearing the UI kit | ADR-004, [ADR-007](project-gov/architecture/decisions/ADR-007-sample-hello-world-react-web.md) |

Start them in that order: each README has the commands. The skeleton keeps them as plain
folders, so that one clone has everything. A new project starts without them.
