# Architecture

The decisions the code obeys, and what surrounds them: how the system should look, what is
still unknown, and where the code isn't there yet.

| Path | What it is | Who writes it |
|---|---|---|
| [`architecture.md`](architecture.md) | The overview: context, building blocks, flows, quality attributes. Current state only | The solution architect, with agents |
| [`decisions/`](decisions/README.md) | The ADRs with their index, the [template](decisions/_template.md), and the [backlog](decisions/backlog.md) of questions that need one | People and agents, from the template. The solution architect ratifies them |
| [`deviations/`](deviations/README.md) | Where the code departs from a ratified ADR, with an exit condition per row | `dev-architecture` proposes a row, and the solution architect adds it |
| [`questions.md`](questions.md) | Open questions (`q…`) and working assumptions (`a…`), cited wherever a claim isn't confirmed | Anyone. Answers carry their date |

## How the parts connect

```mermaid
flowchart LR
    prd["<b>PRD</b><br/>requirement ids"] -->|"cited by"| backlog["<b>ADR backlog</b><br/>a question"]
    backlog -->|"becomes"| adr["<b>ADR</b><br/>DRAFT, then<br/>VISION-RATIFIED"]
    adr -->|"binds"| code["<b>Code</b>"]
    code -->|"departs"| deviation["<b>Deviation</b><br/>with an exit<br/>condition"]
    prd -.->|"impact.py: a changed id<br/>finds every citation"| adr
    %% GitHub's zoom buttons cover the bottom-right corner: a blank box keeps it free
    deviation ~~~ room["#nbsp;"]
    style room fill:none,stroke:none

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    class adr stage
    class prd,backlog,code,deviation open
```

The ids do the connecting. An ADR names the requirements it rests on, so a change to one of
them finds the ADR. A deviation names the ADR it departs from, so a review can tell known debt
from a new problem.
