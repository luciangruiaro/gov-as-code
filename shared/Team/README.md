# Team

The people behind the project and what they expect of each other, plus the live side of
governance: directives, raw ideas, and proposals waiting for a decision. This is the one place
where people's **names** belong. Files in Git name roles, and this folder maps roles to people.

| Path | What | In the daily digest |
|---|---|---|
| [`Team structure.md`](Team%20structure.md) | Roles, people, allocation, time zones, how to reach them | Turns the authors of commits into roles |
| [`Responsibilities matrix.md`](Responsibilities%20matrix.md) | What each role owns, decides and expects from the others, and a RACI per activity | — |
| [`Competency matrix.md`](Competency%20matrix.md) | Skills by person, to plan pairing, cover and hiring | — |
| [`Directives.md`](Directives.md) | Dated directives from the leads: priorities, constraints, milestones | Those dated since the last edition, and those still running |
| [`Bot notes.md`](Bot%20notes.md) | What the digest should know before it writes | Read every time |
| [`Ideas/`](Ideas/README.md) | Each person's raw ideas, dated and unfiltered | Named when a file is saved |
| [`Proposals/`](Proposals/README.md) | Questions that need a decision, with pros, cons and one recommendation | Named when a file is saved |

People write everything here. The team, the agents and the daily digest read it.

## How an idea becomes a rule

```mermaid
flowchart LR
    idea["Idea<br/>Ideas/"] --> proposal["Proposal<br/>Proposals/"]
    proposal --> decision{"A person<br/>decides"}
    decision -->|"approved"| adr["ADR, PRD change,<br/>ticket or plan"]
    decision -->|"rejected"| kept["Kept, with<br/>the reason"]
    %% GitHub's zoom buttons cover the bottom-right corner: a blank box keeps it free
    kept ~~~ room["#nbsp;"]
    style room fill:none,stroke:none

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    class idea,proposal,kept open
    class decision,adr stage
```

An idea costs nothing to write down and binds nobody. A proposal asks for a decision, and it
binds nobody either. Only what has been decided and moved to Git, or to the PRD or the
backlog, changes what people and agents do.
