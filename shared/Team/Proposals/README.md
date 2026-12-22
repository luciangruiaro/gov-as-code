# Team / Proposals

When you need a decision, write down the question, the options with their pros and cons, and
the one option you recommend. The team sees it straight away, and the person who decides has
everything on one page.

Copy [`_template - pros and cons.md`](_template%20-%20pros%20and%20cons.md) and name it
`YYYY-MM-DD - <question in a few words>.md`.

## From open to promoted

| Status | Means | Next |
|---|---|---|
| `open` | It is waiting for a decision | The role named in **Decision by** decides, by the date beside it |
| `approved` | An option was chosen | Promote it: see below |
| `rejected` | No option was chosen, for the reason in its **Outcome** | Nothing. It stays, so nobody asks again unaware |
| `promoted` | It has landed, and its **Outcome** links to where | The place it landed is now the source |

An approved proposal still binds nobody until it is promoted:

- **A technical decision** goes to the ADR backlog (`architecture/decisions/backlog.md`), then
  becomes an ADR.
- **A product decision** changes the master PRD ([`PRD/`](../../PRD/README.md)), and a sync
  follows.
- **Work** becomes a ticket, or a plan in `resources/work/plans/`.

The daily digest names each proposal saved since its last edition, so a new one, and a new
outcome, reach the team the next morning.
