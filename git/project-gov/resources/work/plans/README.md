# Plans

What to build and how, in phases small enough to ship in one session. `dev-plan` writes a plan,
and `dev-map` charts a program that needs several.

| Shape | Path | Says |
|---|---|---|
| A plan | `<YYYY-MM>/<slug>/<slug>.md` | The goal, the locked decisions, the phases, the risks |
| Its status | `<YYYY-MM>/<slug>/STATUS.md` | `# Status: <emoji> <state>`, then one row per phase |
| A phase | `<YYYY-MM>/<slug>/phases/phase-N-<slug>.md` | Its scope, files, tests and the docs to refresh |
| A program's map | `<program>/MAP.md` | The destination, the decisions so far, the frontier, the fog |

## Rules

- The month is when the plan was created. Plans never move, and month folders are never renamed.
- Every plan cites the requirements and the ADRs it implements. `dev-spec` checks the code
  against it, claim by claim.
- Tests and documentation are deliverables of every phase.
