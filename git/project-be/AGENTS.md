# AGENTS.md: rules for project-be

Hello World's API. [`README.md`](README.md) says how to run and test it, and what it answers.

## Rules

- One endpoint, `GET /api/hello`. ADR-006 holds its contract, so a change to it starts there.
- The standard library, plus `psycopg`. Any other runtime dependency starts in ADR-006 too.
- The API only reads. It keeps no state between requests.
- Its configuration comes from the environment, filled from `.env` on a developer's machine.
- Run the tests before you hand over: `py -3.12 -m unittest discover -s tests`.

## Governance

Governed by `project-gov`, cloned beside this repository in `../project-gov`. In this skeleton
both live in one repository, so they always match. A real project names the commit it follows
here. ADRs this repository keeps:

- ADR-004: one job per repository, two contracts, a dependency budget, port 47102.
- ADR-006: one endpoint, the standard library plus `psycopg` only, one CORS origin,
  configuration from the environment, read-only.
