# AGENTS.md: rules for project-db

The schema of Hello World. [`README.md`](README.md) says how to run it and how to change it.

## Rules

- Migrations are numbered and append-only. A merged migration is never edited: a change is a new
  file.
- One table, `greeting`, with one row. No personal or customer data, ever.
- The API's role, `hello_api`, may only `SELECT` from `greeting`.
- Passwords live only in `.env`. A migration that needs one is a shell script that reads the
  environment.

## Governance

Governed by `project-gov`, cloned beside this repository in `../project-gov`. In this skeleton
both live in one repository, so they always match. A real project names the commit it follows
here. ADRs this repository keeps:

- ADR-004: one job per repository, two contracts, a dependency budget, port 47103.
- ADR-005: the official `postgres` image, append-only SQL, a read-only role for the API,
  credentials in `.env`.
