# Deviation register

Where the system as built departs from a **ratified** ADR. The register keeps the ADRs honest
without weakening them: the ADR keeps the vision, and this page keeps the debt, with a
condition that ends each exception.

## Rules

- Add a row on the day the deviation is found, or knowingly introduced. A workaround is allowed
  in the middle of a sprint, as long as it is logged here.
- The `dev-architecture` skill proposes rows. The design authority, the solution architect,
  adds them.
- Remove a row only when a merge has closed it, and link that merge in the commit message.
- Evidence is mainline code (`repo:path:line`), never a ticket. Tickets and documents are
  claims, and the code is the witness.
- A deviation that needs more than a row, such as options or a remediation plan, gets a file of
  its own here: `DEV-0NN-kebab-slug.md`, linked from its row.

## Register

**Severity** is `CRITICAL` (data protection, safety), `HIGH`, `MEDIUM` or `LOW`. **Disposition**
is `remediate-now`, `refactor-planned` (cite the plan), `accepted-until <condition>` or
`tracked`.

| ID | ADR § | As-built deviation | Evidence (mainline code) | Severity | Disposition |
|---|---|---|---|---|---|
| — | — | No deviations recorded yet. | — | — | — |

<!-- Example row:
| DEV-001 | ADR-002 §3.2 | Roles are assigned in the app's admin screen while the provider's groups are not ready | project-be:src/auth/roles.py:41 | MEDIUM | accepted-until q1 answered |
-->
